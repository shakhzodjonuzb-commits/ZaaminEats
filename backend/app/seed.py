from sqlalchemy import select

from app import models  # noqa: F401
from app.core.config import settings
from app.core.db import Base, engine, session_scope
from app.core.security import hash_password
from app.models.auth import Role, User, UserRole
from app.models.catalog import MenuCategory, MenuItem
from app.models.restaurants import Restaurant, RestaurantMembership


def run() -> None:
    if not settings.is_demo:
        raise SystemExit("Seed faqat demo muhitida")
    Base.metadata.create_all(engine)
    with session_scope() as db:
        if db.scalar(select(User).limit(1)):
            return
        users = {}
        for n, code in enumerate(["CUSTOMER", "RESTAURANT_OWNER", "COURIER"], 1):
            role = Role(code=code, name=code.title())
            user = User(phone=f"+99890000000{n}", full_name=f"Demo {code.title()}",
                        password_hash=hash_password(settings.demo_password))
            user.roles.append(UserRole(role=role))
            db.add(user)
            users[code] = user
        db.flush()
        owner = users["RESTAURANT_OWNER"]
        r = Restaurant(owner_user_id=owner.id, name="Zomin Osh Markazi", slug="zomin-osh", phone=owner.phone,
                       category="Milliy", address="Zomin markazi", lat=39.9606, lon=68.3958, status="APPROVED")
        db.add(r)
        db.flush()
        db.add(RestaurantMembership(restaurant_id=r.id, user_id=owner.id))
        cat = MenuCategory(restaurant_id=r.id, name="Asosiy taomlar")
        db.add(cat)
        db.flush()
        for name, price in [("Osh", 35000), ("Somsa", 8000), ("Choy", 5000)]:
            db.add(MenuItem(restaurant_id=r.id, category_id=cat.id, name=name, price_uzs=price))


if __name__ == "__main__":
    run()
    print("Demo ma'lumotlar tayyor")
