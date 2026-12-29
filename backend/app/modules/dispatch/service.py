from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional

from app.modules.pricing.service import haversine_km


@dataclass(frozen=True)
class CourierCandidate:
    courier_id: str
    full_name: str
    vehicle_type: str
    verified: bool
    availability: str  # "ONLINE" | "OFFLINE" | "BUSY" | "SUSPENDED"
    active_deliveries: int
    max_capacity: int
    lat: float
    lng: float
    rating: float            # 0.0 - 5.0
    completion_rate: float   # 0.0 - 1.0
    cancellation_rate: float # 0.0 - 1.0


@dataclass(frozen=True)
class RankedCourier:
    courier: CourierCandidate
    score: float
    distance_km: float


def rank_couriers_for_pickup(
    candidates: Iterable[CourierCandidate],
    pickup_lat: float,
    pickup_lng: float,
    max_pickup_km: float = 12.0,
) -> List[RankedCourier]:
    """
    Transparent weighted dispatch ranking.
    Note: Customer price is NEVER affected by courier rating/reliability.
    Weights:
      - Proximity: 50%
      - Completion rate: 25%
      - Rating: 15%
      - Low cancellation bonus: 10%
    """
    ranked: List[RankedCourier] = []
    for c in candidates:
        if not c.verified:
            continue
        if c.availability != "ONLINE":
            continue
        if c.active_deliveries >= c.max_capacity:
            continue

        dist = float(haversine_km(c.lat, c.lng, pickup_lat, pickup_lng))
        if dist > max_pickup_km:
            continue

        proximity_score = max(0.0, 1.0 - (dist / max_pickup_km))
        rating_score = min(1.0, max(0.0, c.rating / 5.0))
        completion_score = min(1.0, max(0.0, c.completion_rate))
        cancel_score = min(1.0, max(0.0, 1.0 - c.cancellation_rate))

        total_score = round(
            (proximity_score * 0.50)
            + (completion_score * 0.25)
            + (rating_score * 0.15)
            + (cancel_score * 0.10),
            4,
        )
        ranked.append(RankedCourier(courier=c, score=total_score, distance_km=round(dist, 2)))

    ranked.sort(key=lambda r: (-r.score, r.distance_km, r.courier.courier_id))
    return ranked


def select_best_courier(
    candidates: Iterable[CourierCandidate],
    pickup_lat: float,
    pickup_lng: float,
    max_pickup_km: float = 12.0,
) -> Optional[RankedCourier]:
    ranked = rank_couriers_for_pickup(candidates, pickup_lat, pickup_lng, max_pickup_km)
    return ranked[0] if ranked else None
