# ZaaminEats — Narxlash (`docs/PRICING.md`)

Barcha hisob-kitoblar `Decimal` va `ROUND_HALF_UP` bilan butun so'mlarda amalga oshiriladi (`backend/app/modules/pricing/service.py`).

```text
food_service_fee = round_uzs(F * food_service_rate)        # standart: 1%
base_delivery = S + (K * U)                                # standart: 6 000 + K * 2 500
vehicle_adjusted_delivery = max(min_fee, round_uzs(base_delivery * M_vehicle))
courier_service_fee = round_uzs(vehicle_adjusted_delivery * courier_service_rate)
customer_total = F + food_service_fee + vehicle_adjusted_delivery + courier_service_fee
```

- `F`: taomlar qiymati (so'm)
- `S`: boshlang'ich yetkazish narxi (`6 000 so'm`)
- `K`: taxminiy yo'l masofasi (`DEMO_ESTIMATE`)
- `U`: har km narxi (`2 500 so'm`)
- `M_vehicle`: `BICYCLE=1.00`, `E_SCOOTER=1.05`, `MOTORCYCLE=1.15`, `CAR=1.35`
- Kuryer reytingi mijoz narxini **hech qachon** oshirmaydi.
- Har bir buyurtma yaratilganda narxlar **o'zgarmas (immutable) `price_snapshot`** sifatida saqlanadi.
