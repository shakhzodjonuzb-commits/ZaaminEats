"""Deterministic, idempotent database seed script for ZaaminEats."""

from __future__ import annotations

import os
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import (
    CourierProfile,
    MenuCategory,
    MenuItem,
    PricingRule,
    Restaurant,
    User,
)
from app.seed_data import DEMO_COURIERS, DEMO_RESTAURANTS


def _get_or_create_user(db, email: str, full_name: str, role: str, password: str, phone: str = "") -> User:
    existing = db.scalar(select(User).where(User.email == email.lower()))
    if existing:
        return existing
    user = User(
        email=email.lower(),
        full_name=full_name,
        phone=phone or None,
        password_hash=hash_password(password),
        identity_provider="local_seed",
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def seed() -> None:
    db = SessionLocal()
    try:
        # 1. Seed default pricing rule
        if not db.scalar(select(PricingRule).where(PricingRule.key == "default")):
            db.add(PricingRule(key="default"))

        # 2. Seed demo users (development-only credentials from env with safe local defaults)
        _get_or_create_user(
            db,
            os.getenv("SEED_ADMIN_EMAIL", "admin@zaamineats.uz"),
            "ZaaminEats Super Admin (Demo)",
            "SUPER_ADMIN",
            os.getenv("SEED_ADMIN_PASSWORD", "ChangeMeAdmin!2026"),
            "+998901000001",
        )
        rest_user = _get_or_create_user(
            db,
            os.getenv("SEED_RESTAURANT_EMAIL", "oshxona@zaamineats.uz"),
            "Zomin Osh Markazi Hamkori (Demo)",
            "RESTAURANT",
            os.getenv("SEED_RESTAURANT_PASSWORD", "ChangeMeRest!2026"),
            "+998901000002",
        )
        courier_user = _get_or_create_user(
            db,
            os.getenv("SEED_COURIER_EMAIL", "kuryer@zaamineats.uz"),
            "Sardor Alimov (Demo Kuryer)",
            "COURIER",
            os.getenv("SEED_COURIER_PASSWORD", "ChangeMeCourier!2026"),
            "+998901000003",
        )
        _get_or_create_user(
            db,
            os.getenv("SEED_CUSTOMER_EMAIL", "mijoz@zaamineats.uz"),
            "Dilnoza Karimova (Demo Mijoz)",
            "CUSTOMER",
            os.getenv("SEED_CUSTOMER_PASSWORD", "ChangeMeCustomer!2026"),
            "+998901000004",
        )

        # 3. Seed 8 demo restaurants + categories + 85+ dishes (idempotent by slug)
        for idx, rdata in enumerate(DEMO_RESTAURANTS):
            rest = db.scalar(select(Restaurant).where(Restaurant.slug == rdata["slug"]))
            if not rest:
                rest = Restaurant(
                    slug=rdata["slug"],
                    owner_user_id=rest_user.id if idx == 0 else None,
                    name=rdata["name"],
                    cuisine=rdata["cuisine"],
                    description=rdata["description"],
                    address=rdata["address"],
                    lat=rdata["lat"],
                    lng=rdata["lng"],
                    rating=rdata["rating"],
                    review_count=rdata["review_count"],
                    prep_minutes=rdata["prep_minutes"],
                    delivery_eta=rdata["delivery_eta"],
                    min_order_uzs=rdata["min_order_uzs"],
                    price_tier=rdata["price_tier"],
                    hours=rdata["hours"],
                    cover_url=rdata["cover_url"],
                    tags=rdata["tags"],
                    is_featured=rdata["is_featured"],
                    is_open=rdata["is_open"],
                    is_demo=True,
                    approval_status="APPROVED",
                )
                db.add(rest)
                db.flush()

            for c_idx, cdata in enumerate(rdata["categories"]):
                cat = db.scalar(
                    select(MenuCategory).where(
                        MenuCategory.restaurant_id == rest.id,
                        MenuCategory.name == cdata["name"],
                    )
                )
                if not cat:
                    cat = MenuCategory(
                        restaurant_id=rest.id,
                        name=cdata["name"],
                        sort_order=c_idx,
                    )
                    db.add(cat)
                    db.flush()

                for i_idx, (name, desc, price, img_url, avail) in enumerate(cdata["items"]):
                    exists_item = db.scalar(
                        select(MenuItem).where(
                            MenuItem.category_id == cat.id,
                            MenuItem.name == name,
                        )
                    )
                    if not exists_item:
                        db.add(
                            MenuItem(
                                restaurant_id=rest.id,
                                category_id=cat.id,
                                name=name,
                                description=desc,
                                price_uzs=price,
                                image_url=img_url,
                                is_available=avail,
                                sort_order=i_idx,
                            )
                        )

        # 4. Seed demo couriers (idempotent by phone)
        for c_idx, cdata in enumerate(DEMO_COURIERS):
            existing_c = db.scalar(select(CourierProfile).where(CourierProfile.phone == cdata["phone"]))
            if not existing_c:
                db.add(
                    CourierProfile(
                        user_id=courier_user.id if c_idx == 0 else None,
                        full_name=cdata["full_name"],
                        phone=cdata["phone"],
                        vehicle_type=cdata["vehicle_type"],
                        verified=cdata["verified"],
                        availability=cdata["availability"],
                        lat=cdata["lat"],
                        lng=cdata["lng"],
                        rating=cdata["rating"],
                        completion_rate=cdata["completion_rate"],
                        cancellation_rate=cdata["cancellation_rate"],
                        completed_today=cdata["completed_today"],
                        is_demo=True,
                    )
                )

        db.commit()
        print("ZaaminEats seed completed idempotently.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
