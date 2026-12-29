from decimal import ROUND_HALF_UP, Decimal
from math import asin, cos, radians, sin, sqrt

from app.core.errors import ConflictError, ValidationError

# (from, to): role allowed to make the move
TRANSITIONS = {
    ("RESTAURANT_PENDING", "ACCEPTED"): "RESTAURANT_OWNER",
    ("RESTAURANT_PENDING", "REJECTED"): "RESTAURANT_OWNER",
    ("RESTAURANT_PENDING", "CANCELLED"): "CUSTOMER",
    ("ACCEPTED", "CANCELLED"): "CUSTOMER",
    ("ACCEPTED", "PREPARING"): "RESTAURANT_OWNER",
    ("PREPARING", "READY_FOR_PICKUP"): "RESTAURANT_OWNER",
    ("READY_FOR_PICKUP", "COURIER_ASSIGNED"): "COURIER",
    ("COURIER_ASSIGNED", "PICKED_UP"): "COURIER",
    ("PICKED_UP", "ON_THE_WAY"): "COURIER",
    ("ON_THE_WAY", "DELIVERED"): "COURIER",
}
TARIFF = dict(start=5000, per_km=2000, vehicle=Decimal("1"), food_rate=Decimal("0.01"),
              courier_rate=Decimal("0.05"), max_km=15, beneficiary="PLATFORM")


def uzs(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def distance_km(a_lat, a_lon, b_lat, b_lon) -> Decimal:
    h = sin(radians(b_lat - a_lat) / 2) ** 2 + cos(radians(a_lat)) * cos(radians(b_lat)) * sin(radians(b_lon - a_lon) / 2) ** 2
    return Decimal(f"{12742 * asin(sqrt(h)):.2f}")


def quote(food: int, km: Decimal) -> dict:
    if km > TARIFF["max_km"]:
        raise ValidationError("Manzil yetkazib berish hududidan tashqarida", "OUT_OF_RANGE")
    service = uzs(food * TARIFF["food_rate"])
    delivery = uzs((TARIFF["start"] + km * TARIFF["per_km"]) * TARIFF["vehicle"])
    courier = uzs(delivery * TARIFF["courier_rate"])
    return dict(food=food, food_service_fee=service, delivery=delivery, courier_service_fee=courier,
                total=food + service + delivery + courier, distance_km=str(km),
                distance_source="DEMO_ESTIMATE", beneficiary=TARIFF["beneficiary"], version=1)


def check_move(current: str, to: str, roles: set[str]) -> None:
    if TRANSITIONS.get((current, to)) not in roles:
        raise ConflictError("Bu holatga o'tish mumkin emas", "ILLEGAL_TRANSITION")
