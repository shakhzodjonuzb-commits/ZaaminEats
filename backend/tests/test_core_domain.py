from __future__ import annotations

import time
import unittest
from decimal import Decimal

from app.core.security import create_hs256_jwt, hash_password, verify_hs256_jwt, verify_password
from app.modules.dispatch.service import CourierCandidate, select_best_courier
from app.modules.orders.state_machine import (
    ACCEPTED,
    CANCELLED,
    COURIER_ASSIGNED,
    DELIVERED,
    ON_THE_WAY,
    PICKED_UP,
    PREPARING,
    READY_FOR_PICKUP,
    REJECTED,
    RESTAURANT_PENDING,
    TransitionError,
    ensure_payment_excluded,
    validate_transition,
)
from app.modules.pricing.service import (
    PricingConfig,
    calculate_order_price,
    estimate_demo_route_km,
    round_uzs,
)
from app.seed_data import DEMO_COURIERS, DEMO_RESTAURANTS


class TestPricingEngine(unittest.TestCase):
    def test_round_uzs_half_up(self):
        self.assertEqual(round_uzs(Decimal("100.5")), 101)
        self.assertEqual(round_uzs(Decimal("100.4")), 100)

    def test_exact_formula_platform_beneficiary(self):
        cfg = PricingConfig(
            food_service_rate=Decimal("0.01"),
            starting_delivery_fee=6000,
            per_km_rate=2500,
            min_delivery_fee=7000,
            courier_service_rate=Decimal("0.05"),
            courier_fee_beneficiary="PLATFORM",
        )
        snap = calculate_order_price(100_000, Decimal("2.0"), "MOTORCYCLE", cfg)
        self.assertEqual(snap.food_service_fee, 1000)
        self.assertEqual(snap.base_delivery_fee, 11000)
        self.assertEqual(snap.vehicle_adjusted_delivery_fee, 12650)
        self.assertEqual(snap.courier_service_fee, 633)  # 12650 * 0.05 = 632.5 -> 633
        self.assertEqual(snap.customer_total, 100_000 + 1000 + 12650 + 633)
        self.assertEqual(snap.estimated_courier_payout, 12650)
        self.assertEqual(snap.payment_status, "NOT_CONFIGURED")

    def test_courier_beneficiary_payout(self):
        cfg = PricingConfig(courier_fee_beneficiary="COURIER")
        snap = calculate_order_price(50_000, Decimal("1.0"), "BICYCLE", cfg)
        self.assertEqual(snap.estimated_courier_payout, snap.vehicle_adjusted_delivery_fee + snap.courier_service_fee)

    def test_min_delivery_fee_and_max_distance(self):
        cfg = PricingConfig(starting_delivery_fee=2000, per_km_rate=1000, min_delivery_fee=7000, max_service_distance_km=Decimal("10"))
        snap = calculate_order_price(20_000, Decimal("0.5"), "BICYCLE", cfg)
        self.assertEqual(snap.vehicle_adjusted_delivery_fee, 7000)
        with self.assertRaises(ValueError):
            calculate_order_price(20_000, Decimal("12.0"), "CAR", cfg)

    def test_demo_route_distance_estimate(self):
        d = estimate_demo_route_km(39.9606, 68.3958, 39.9631, 68.3912)
        self.assertGreaterEqual(d, Decimal("0.50"))


class TestOrderStateMachine(unittest.TestCase):
    def test_full_happy_path_system(self):
        chain = [
            (RESTAURANT_PENDING, ACCEPTED),
            (ACCEPTED, PREPARING),
            (PREPARING, READY_FOR_PICKUP),
            (READY_FOR_PICKUP, COURIER_ASSIGNED),
            (COURIER_ASSIGNED, PICKED_UP),
            (PICKED_UP, ON_THE_WAY),
            (ON_THE_WAY, DELIVERED),
        ]
        for a, b in chain:
            validate_transition(a, b, "SYSTEM", "demo")

    def test_forbidden_skip_and_role(self):
        with self.assertRaises(TransitionError):
            validate_transition(RESTAURANT_PENDING, DELIVERED, "COURIER", "")
        with self.assertRaises(TransitionError):
            validate_transition(RESTAURANT_PENDING, ACCEPTED, "CUSTOMER", "")

    def test_reason_required_for_reject_and_cancel(self):
        with self.assertRaises(TransitionError):
            validate_transition(RESTAURANT_PENDING, REJECTED, "RESTAURANT", "")
        validate_transition(RESTAURANT_PENDING, REJECTED, "RESTAURANT", "Mahsulot tugadi")
        validate_transition(RESTAURANT_PENDING, CANCELLED, "CUSTOMER", "Fikrim o'zgardi")

    def test_payment_exclusion_invariant(self):
        ensure_payment_excluded("NOT_CONFIGURED")
        with self.assertRaises(ValueError):
            ensure_payment_excluded("PAID")


class TestDispatchEngine(unittest.TestCase):
    def test_selects_best_verified_online_courier(self):
        candidates = [
            CourierCandidate("c1", "Offline", "CAR", True, "OFFLINE", 0, 2, 39.9606, 68.3958, 5.0, 1.0, 0.0),
            CourierCandidate("c2", "Unverified", "CAR", False, "ONLINE", 0, 2, 39.9606, 68.3958, 5.0, 1.0, 0.0),
            CourierCandidate("c3", "Full", "CAR", True, "ONLINE", 2, 2, 39.9606, 68.3958, 5.0, 1.0, 0.0),
            CourierCandidate("c4", "Near Good", "MOTORCYCLE", True, "ONLINE", 0, 2, 39.9610, 68.3960, 4.9, 0.98, 0.02),
            CourierCandidate("c5", "Far", "CAR", True, "ONLINE", 0, 2, 39.9900, 68.4200, 4.7, 0.90, 0.05),
        ]
        best = select_best_courier(candidates, 39.9606, 68.3958)
        self.assertIsNotNone(best)
        self.assertEqual(best.courier.courier_id, "c4")


class TestSecurityAndJWT(unittest.TestCase):
    def test_password_hash_and_verify(self):
        h = hash_password("ZaaminStrong!2026")
        self.assertTrue(verify_password("ZaaminStrong!2026", h))
        self.assertFalse(verify_password("wrong", h))

    def test_hs256_jwt_verify_and_expiry(self):
        secret = "test-secret-for-netlify-identity-verification-32b"
        token = create_hs256_jwt(
            {
                "sub": "user-123",
                "email": "test@zaamineats.uz",
                "app_metadata": {"roles": ["customer"]},
                "exp": int(time.time()) + 300,
            },
            secret,
        )
        claims = verify_hs256_jwt(token, secret)
        self.assertEqual(claims["sub"], "user-123")
        with self.assertRaises(ValueError):
            verify_hs256_jwt(token, "wrong-secret")

        expired = create_hs256_jwt({"sub": "u", "exp": int(time.time()) - 10}, secret)
        with self.assertRaises(ValueError):
            verify_hs256_jwt(expired, secret)


class TestSeedDataCompleteness(unittest.TestCase):
    def test_at_least_8_restaurants_and_10_dishes_each(self):
        self.assertGreaterEqual(len(DEMO_RESTAURANTS), 8)
        for rest in DEMO_RESTAURANTS:
            dish_count = sum(len(cat["items"]) for cat in rest["categories"])
            self.assertGreaterEqual(dish_count, 10, f"{rest['name']} has only {dish_count} dishes")
            for cat in rest["categories"]:
                for name, desc, price, img_url, avail in cat["items"]:
                    self.assertTrue(name)
                    self.assertGreater(price, 0)
                    self.assertTrue(img_url.startswith("https://"))

    def test_demo_couriers_seeded(self):
        self.assertGreaterEqual(len(DEMO_COURIERS), 4)
        online_verified = [c for c in DEMO_COURIERS if c["verified"] and c["availability"] == "ONLINE"]
        self.assertGreaterEqual(len(online_verified), 3)


if __name__ == "__main__":
    unittest.main()
