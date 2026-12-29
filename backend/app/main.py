from datetime import timedelta, timezone

from fastapi import Depends, FastAPI, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models  # noqa: F401
from app.core import security
from app.core.config import settings
from app.core.db import get_db
from app.core.errors import ConflictError, DomainError, NotFoundError, PermissionDeniedError, ValidationError, register_exception_handlers
from app.core.timeutil import iso, utcnow
from app.models.auth import Session as AuthSession, User
from app.models.catalog import MenuItem
from app.models.orders import Order
from app.models.restaurants import Restaurant, RestaurantMembership
from app.services import check_move, distance_km, quote

app = FastAPI(title=settings.app_name)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_methods=["*"], allow_headers=["*"])
register_exception_handlers(app)


class Login(BaseModel):
    phone: str
    password: str


class Line(BaseModel):
    item_id: int
    qty: int = Field(ge=1, le=50)


class NewOrder(BaseModel):
    restaurant_id: int
    address: str = Field(min_length=3, max_length=250)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    lines: list[Line] = Field(min_length=1, max_length=50)


class Move(BaseModel):
    to: str
    version: int
    reason: str = Field("", max_length=300)


def current_user(authorization: str = Header(""), db: Session = Depends(get_db)) -> User:
    token = authorization.removeprefix("Bearer ")
    s = db.scalar(select(AuthSession).where(AuthSession.token_hash == security.hash_token(token)))
    if not s or s.revoked_at or s.expires_at.replace(tzinfo=timezone.utc) < utcnow() or not s.user.is_active:
        raise DomainError("UNAUTHORIZED", "Qayta kiring", 401)
    return s.user


def roles_of(user: User) -> set[str]:
    return {r.role.code for r in user.roles}


def scope(db: Session, user: User):
    """Orders this user is allowed to see."""
    roles = roles_of(user)
    if "CUSTOMER" in roles:
        return select(Order).where(Order.customer_id == user.id)
    if "RESTAURANT_OWNER" in roles:
        mine = select(RestaurantMembership.restaurant_id).where(RestaurantMembership.user_id == user.id)
        return select(Order).where(Order.restaurant_id.in_(mine))
    if "COURIER" in roles:
        return select(Order).where((Order.courier_id == user.id) | ((Order.status == "READY_FOR_PICKUP") & Order.courier_id.is_(None)))
    raise PermissionDeniedError()


def view(o: Order, user: User) -> dict:
    data = dict(id=o.id, number=f"ZE-{o.id:06d}", status=o.status, version=o.version,
                restaurant_id=o.restaurant_id, payment_status=o.payment_status, created_at=iso(o.created_at))
    offer = "COURIER" in roles_of(user) and o.courier_id != user.id
    if not offer:  # unaccepted offers expose no customer data
        data.update(address=o.address, items=o.items, pricing=o.pricing, history=o.history)
    return data


def event(user: User, status: str, reason: str = "") -> dict:
    return dict(status=status, actor=user.id, reason=reason, at=iso(utcnow()))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/auth/login")
def login(body: Login, request: Request, db: Session = Depends(get_db)):
    if not security.check_rate_limit(f"login:{security.client_ip(request)}"):
        raise DomainError("RATE_LIMITED", "Birozdan keyin urinib ko'ring", 429)
    user = db.scalar(select(User).where(User.phone == body.phone))
    if not user or not user.is_active or not security.verify_password(body.password, user.password_hash):
        raise DomainError("BAD_CREDENTIALS", "Telefon yoki parol noto'g'ri", 401)
    token = security.generate_session_token()
    db.add(AuthSession(user_id=user.id, token_hash=security.hash_token(token),
                       expires_at=utcnow() + timedelta(hours=settings.token_ttl_hours)))
    db.commit()
    return {"token": token, "roles": sorted(roles_of(user))}


@app.get("/api/v1/restaurants")
def restaurants(db: Session = Depends(get_db)):
    rows = db.scalars(select(Restaurant).where(Restaurant.status == "APPROVED"))
    return [dict(id=r.id, name=r.name, category=r.category, is_open=r.is_open and not r.is_paused) for r in rows]


@app.get("/api/v1/restaurants/{rid}/menu")
def menu(rid: int, db: Session = Depends(get_db)):
    rows = db.scalars(select(MenuItem).where(MenuItem.restaurant_id == rid, MenuItem.is_available))
    return [dict(id=i.id, name=i.name, price_uzs=i.price_uzs) for i in rows]


def prepare(body: NewOrder, db: Session):
    r = db.get(Restaurant, body.restaurant_id)
    if not r or r.status != "APPROVED" or not r.is_open or r.is_paused:
        raise ValidationError("Restoran hozir buyurtma qabul qilmaydi", "RESTAURANT_CLOSED")
    items = []
    for line in body.lines:
        item = db.get(MenuItem, line.item_id)
        if not item or item.restaurant_id != r.id or not item.is_available:
            raise ValidationError("Taom mavjud emas", "ITEM_UNAVAILABLE")
        items.append(dict(id=item.id, name=item.name, price_uzs=item.price_uzs, qty=line.qty))
    food = sum(i["price_uzs"] * i["qty"] for i in items)
    if food < r.min_order_uzs:
        raise ValidationError("Minimal buyurtma summasi yetarli emas", "BELOW_MINIMUM")
    return r, items, quote(food, distance_km(r.lat, r.lon, body.lat, body.lon))


@app.post("/api/v1/quote")
def preview(body: NewOrder, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return prepare(body, db)[2]


@app.post("/api/v1/orders", status_code=201)
def create_order(body: NewOrder, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if "CUSTOMER" not in roles_of(user):
        raise PermissionDeniedError()
    r, items, pricing = prepare(body, db)
    order = Order(customer_id=user.id, restaurant_id=r.id, address=body.address, items=items,
                  pricing=pricing,
                  history=[event(user, "RESTAURANT_PENDING")])
    db.add(order)
    db.commit()
    return view(order, user)


@app.get("/api/v1/orders")
def list_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [view(o, user) for o in db.scalars(scope(db, user).order_by(Order.id.desc()).limit(50))]


@app.post("/api/v1/orders/{oid}/transition")
def transition(oid: int, body: Move, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = db.scalar(scope(db, user).where(Order.id == oid))
    if not o:
        raise NotFoundError()
    if o.version != body.version:
        raise ConflictError("Buyurtma o'zgargan, yangilang", "STALE_VERSION")
    check_move(o.status, body.to, roles_of(user))
    if body.to in {"REJECTED", "CANCELLED"} and not body.reason.strip():
        raise ValidationError("Sababini yozing", "REASON_REQUIRED")
    if body.to == "COURIER_ASSIGNED":
        o.courier_id = user.id
    o.status, o.version = body.to, o.version + 1
    o.history = [*o.history, event(user, body.to, body.reason)]
    db.commit()
    return view(o, user)
