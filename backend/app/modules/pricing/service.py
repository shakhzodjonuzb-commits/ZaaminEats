from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Literal

Beneficiary = Literal["PLATFORM", "COURIER"]

VEHICLE_COEFFICIENTS: Dict[str, Decimal] = {
    "BICYCLE": Decimal("1.00"),
    "E_SCOOTER": Decimal("1.05"),
    "MOTORCYCLE": Decimal("1.15"),
    "CAR": Decimal("1.35"),
}


def round_uzs(value: Decimal) -> int:
    """Round UZS amount deterministically to whole so'm using ROUND_HALF_UP."""
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> Decimal:
    """Return straight-line Haversine distance in km (not road route)."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return Decimal(str(round(r * c, 2)))


def estimate_demo_route_km(lat1: float, lng1: float, lat2: float, lng2: float) -> Decimal:
    """
    Demo fallback distance estimate when no external routing API is configured.
    Applies a 1.28 road-winding factor to straight-line distance and clamps min 0.5 km.
    Always labeled DEMO_ESTIMATE, never claimed as verified road distance.
    """
    straight = haversine_km(lat1, lng1, lat2, lng2)
    est = max(Decimal("0.50"), (straight * Decimal("1.28")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return est


@dataclass(frozen=True)
class PricingConfig:
    food_service_rate: Decimal = Decimal("0.01")       # 1%
    starting_delivery_fee: int = 6000                  # S (UZS)
    per_km_rate: int = 2500                            # U (UZS / km)
    min_delivery_fee: int = 7000                       # UZS
    max_service_distance_km: Decimal = Decimal("15.0") # km
    courier_service_rate: Decimal = Decimal("0.05")    # 5% of adjusted delivery fee
    courier_fee_beneficiary: Beneficiary = "PLATFORM"
    calculation_version: str = "2026-12-v1"
    enabled: bool = True


@dataclass(frozen=True)
class PriceSnapshot:
    calculation_version: str
    food_subtotal: int
    food_service_rate: str
    food_service_fee: int
    starting_delivery_fee: int
    distance_km: str
    distance_source: str  # "DEMO_ESTIMATE" | "ROUTING_API"
    per_km_rate: int
    vehicle_type: str
    vehicle_coefficient: str
    base_delivery_fee: int
    vehicle_adjusted_delivery_fee: int
    courier_service_rate: str
    courier_service_fee: int
    courier_fee_beneficiary: Beneficiary
    customer_total: int
    estimated_courier_payout: int
    payment_status: str = "NOT_CONFIGURED"

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def calculate_order_price(
    food_subtotal: int,
    distance_km: Decimal,
    vehicle_type: str = "MOTORCYCLE",
    config: PricingConfig | None = None,
    distance_source: str = "DEMO_ESTIMATE",
    vehicle_coefficients: Dict[str, Decimal] | None = None,
) -> PriceSnapshot:
    """
    Calculate transparent, exact UZS pricing snapshot.
    Does not depend on courier rating (reputation never silently raises customer price).
    """
    cfg = config or PricingConfig()
    if food_subtotal < 0:
        raise ValueError("Taomlar narxi manfiy bo'lishi mumkin emas.")
    if distance_km < 0:
        raise ValueError("Masofa manfiy bo'lishi mumkin emas.")
    if distance_km > cfg.max_service_distance_km:
        raise ValueError(
            f"Yetkazib berish masofasi ({distance_km} km) ruxsat etilgan chegaradan ({cfg.max_service_distance_km} km) katta."
        )

    coeffs = vehicle_coefficients or VEHICLE_COEFFICIENTS
    vtype = vehicle_type.upper()
    m_vehicle = coeffs.get(vtype, Decimal("1.00"))

    f_dec = Decimal(food_subtotal)
    food_service_fee = round_uzs(f_dec * cfg.food_service_rate)

    base_delivery_dec = Decimal(cfg.starting_delivery_fee) + (distance_km * Decimal(cfg.per_km_rate))
    base_delivery = round_uzs(base_delivery_dec)

    adjusted_dec = Decimal(base_delivery) * m_vehicle
    vehicle_adjusted = max(cfg.min_delivery_fee, round_uzs(adjusted_dec))

    courier_service_fee = round_uzs(Decimal(vehicle_adjusted) * cfg.courier_service_rate)
    customer_total = food_subtotal + food_service_fee + vehicle_adjusted + courier_service_fee

    # Avoid double counting courier fee in estimated courier payout
    if cfg.courier_fee_beneficiary == "COURIER":
        estimated_payout = vehicle_adjusted + courier_service_fee
    else:
        estimated_payout = vehicle_adjusted

    return PriceSnapshot(
        calculation_version=cfg.calculation_version,
        food_subtotal=food_subtotal,
        food_service_rate=str(cfg.food_service_rate),
        food_service_fee=food_service_fee,
        starting_delivery_fee=cfg.starting_delivery_fee,
        distance_km=str(distance_km.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        distance_source=distance_source,
        per_km_rate=cfg.per_km_rate,
        vehicle_type=vtype,
        vehicle_coefficient=str(m_vehicle),
        base_delivery_fee=base_delivery,
        vehicle_adjusted_delivery_fee=vehicle_adjusted,
        courier_service_rate=str(cfg.courier_service_rate),
        courier_service_fee=courier_service_fee,
        courier_fee_beneficiary=cfg.courier_fee_beneficiary,
        customer_total=customer_total,
        estimated_courier_payout=estimated_payout,
        payment_status="NOT_CONFIGURED",
    )
