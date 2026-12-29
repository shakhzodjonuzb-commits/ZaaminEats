from __future__ import annotations

import asyncio
import json
import logging
import secrets
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, AsyncGenerator, Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import SessionLocal, get_db
from app.core.security import (
    create_local_access_token,
    hash_password,
    verify_bearer_token,
    verify_password,
)
from app.models import (
    AuditLog,
    CourierProfile,
    MenuCategory,
    MenuItem,
    Order,
    OrderItem,
    OrderStatusHistory,
    PricingRule,
    Restaurant,
    Review,
    SupportCase,
    User,
)
from app.modules.dispatch.service import CourierCandidate, select_best_courier
from app.modules.orders.state_machine import (
    ACCEPTED,
    COURIER_ASSIGNED,
    DELIVERED,
    ON_THE_WAY,
    PICKED_UP,
    PREPARING,
    READY_FOR_PICKUP,
    RESTAURANT_PENDING,
    STATE_LABELS_UZ,
    WAITING_FOR_COURIER,
    TransitionError,
    ensure_payment_excluded,
    validate_transition,
)
from app.modules.pricing.service import (
    PricingConfig,
    calculate_order_price,
    estimate_demo_route_km,
)

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("zaamineats")

ADMIN_ROLES = {"SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT", "CATALOG_MANAGER", "ANALYST"}
_active_demo_tasks: Dict[str, asyncio.Task[None]] = {}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _pricing_config_from_rule(rule: Optional[PricingRule]) -> PricingConfig:
    if not rule:
        return PricingConfig()
    return PricingConfig(
        food_service_rate=Decimal(rule.food_service_rate),
        starting_delivery_fee=rule.starting_delivery_fee,
        per_km_rate=rule.per_km_rate,
        min_delivery_fee=rule.min_delivery_fee,
        max_service_distance_km=Decimal(rule.max_service_distance_km),
        courier_service_rate=Decimal(rule.courier_service_rate),
        courier_fee_beneficiary="COURIER" if rule.courier_fee_beneficiary == "COURIER" else "PLATFORM",
        calculation_version=rule.calculation_version,
    )


def _append_audit(
    db: Session,
    actor_id: Optional[str],
    actor_role: str,
    action: str,
    target_type: str,
    target_id: str,
    reason: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=actor_id,
            actor_role=actor_role,
            action=action,
            target_type=target_type,
            target_id=target_id,
            reason=reason,
            metadata_json=metadata or {},
        )
    )


def _auto_assign_courier(db: Session, order: Order, restaurant: Restaurant) -> Optional[CourierProfile]:
    couriers = list(db.scalars(select(CourierProfile).where(CourierProfile.verified.is_(True))))
    active_counts_rows = db.execute(
        select(Order.courier_id, func.count(Order.id))
        .where(Order.status.in_([COURIER_ASSIGNED, PICKED_UP, ON_THE_WAY]))
        .group_by(Order.courier_id)
    ).all()
    active_map = {row[0]: int(row[1]) for row in active_counts_rows if row[0]}

    candidates = [
        CourierCandidate(
            courier_id=c.id,
            full_name=c.full_name,
            vehicle_type=c.vehicle_type,
            verified=c.verified,
            availability=c.availability,
            active_deliveries=active_map.get(c.id, 0),
            max_capacity=2,
            lat=c.lat,
            lng=c.lng,
            rating=c.rating,
            completion_rate=c.completion_rate,
            cancellation_rate=c.cancellation_rate,
        )
        for c in couriers
    ]
    best = select_best_courier(candidates, restaurant.lat, restaurant.lng)
    if not best:
        return None
    chosen = next((c for c in couriers if c.id == best.courier.courier_id), None)
    if chosen:
        order.courier_id = chosen.id
    return chosen


async def _run_auto_demo_progression(order_id: str) -> None:
    """Advance a demo order through restaurant & courier stages automatically."""
    step = max(2, settings.auto_demo_step_seconds)
    steps = [
        (ACCEPTED, "Demo restoran buyurtmani avtomatik qabul qildi."),
        (PREPARING, "Demo oshxonada taomlar tayyorlanmoqda."),
        (READY_FOR_PICKUP, "Buyurtma tayyor, bo'sh demo kuryer qidirilmoqda."),
        (COURIER_ASSIGNED, "Bo'sh demo kuryer avtomatik biriktirildi."),
        (PICKED_UP, "Kuryer buyurtmani restorandan oldi."),
        (ON_THE_WAY, "Kuryer sizning manzilingiz tomon yo'lda."),
        (DELIVERED, "Demo yetkazib berish yakunlandi. Yoqimli ishtaha!"),
    ]
    try:
        for next_status, note in steps:
            await asyncio.sleep(step)
            db = SessionLocal()
            try:
                order = db.get(Order, order_id)
                if not order or order.status in {"CANCELLED", "REJECTED", "DELIVERY_ISSUE", DELIVERED}:
                    return
                if next_status == COURIER_ASSIGNED:
                    rest = db.get(Restaurant, order.restaurant_id)
                    if not rest:
                        return
                    chosen = _auto_assign_courier(db, order, rest)
                    if not chosen:
                        if order.status != WAITING_FOR_COURIER:
                            prev = order.status
                            order.status = WAITING_FOR_COURIER
                            order.version += 1
                            db.add(
                                OrderStatusHistory(
                                    order_id=order.id,
                                    from_status=prev,
                                    to_status=WAITING_FOR_COURIER,
                                    actor_role="SYSTEM",
                                    reason="Hozircha bo'sh demo kuryer topilmadi.",
                                )
                            )
                            db.commit()
                        return
                    note = f"{chosen.full_name} avtomatik biriktirildi."
                elif order.status != next_status:
                    try:
                        validate_transition(order.status, next_status, "SYSTEM", note)
                    except TransitionError:
                        return

                prev_status = order.status
                order.status = next_status
                order.version += 1
                order.updated_at = _utcnow()
                db.add(
                    OrderStatusHistory(
                        order_id=order.id,
                        from_status=prev_status,
                        to_status=next_status,
                        actor_role="SYSTEM",
                        reason=note,
                    )
                )
                db.commit()
            finally:
                db.close()
    except asyncio.CancelledError:
        return
    finally:
        _active_demo_tasks.pop(order_id, None)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("ZaaminEats API starting (env=%s, demo_mode=%s)", settings.env, settings.demo_mode)
    yield
    for task in list(_active_demo_tasks.values()):
        task.cancel()


app = FastAPI(
    title="ZaaminEats API",
    version="1.0.0",
    description="Zomin uchun ko'p tomonlama taom yetkazib berish platformasi API (to'lov integratsiyasisiz demo).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID", str(uuid.uuid4())[:12])
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    return response


# ----------------- Auth Dependencies -----------------
async def get_current_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Avtorizatsiya tokeni talab qilinadi.")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        identity = await verify_bearer_token(token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    user = None
    if identity.subject:
        user = db.scalar(select(User).where(User.external_subject == identity.subject))
    if not user and identity.email:
        user = db.scalar(select(User).where(User.email == identity.email))
    if not user and identity.provider == "local_jwt" and identity.subject:
        user = db.get(User, identity.subject)

    # Auto-provision new Netlify Identity users strictly as CUSTOMER
    if not user and identity.provider == "netlify_identity" and identity.email:
        user = User(
            email=identity.email,
            full_name=identity.full_name or identity.email.split("@")[0],
            identity_provider="netlify_identity",
            external_subject=identity.subject or None,
            role="CUSTOMER",
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Foydalanuvchi topilmadi yoki bloklangan.")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role not in ADMIN_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin huquqi talab qilinadi.")
    return user


# ----------------- Schemas -----------------
class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2, max_length=120)
    phone: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class RoleRequestBody(BaseModel):
    requested_role: str  # "RESTAURANT" | "COURIER"


class ApproveRoleBody(BaseModel):
    role: str
    reason: str = "Admin tasdig'i"


class CartItemInput(BaseModel):
    menu_item_id: str
    quantity: int = Field(ge=1, le=50)


class QuoteRequest(BaseModel):
    restaurant_id: str
    items: List[CartItemInput]
    delivery_lat: float = 39.9606
    delivery_lng: float = 68.3958
    vehicle_type: str = "MOTORCYCLE"


class CreateOrderRequest(BaseModel):
    restaurant_id: str
    items: List[CartItemInput]
    delivery_address: str = Field(min_length=4, max_length=255)
    delivery_notes: str = ""
    delivery_lat: float = 39.9606
    delivery_lng: float = 68.3958
    vehicle_type: str = "MOTORCYCLE"
    auto_demo: bool = True


class TransitionBody(BaseModel):
    to_status: str
    reason: str = ""
    expected_version: Optional[int] = None


class ReviewBody(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = ""


class SupportBody(BaseModel):
    order_id: Optional[str] = None
    subject: str = Field(min_length=3, max_length=160)
    message: str = Field(min_length=5, max_length=2000)


class PricingUpdateBody(BaseModel):
    food_service_rate: Optional[str] = None
    starting_delivery_fee: Optional[int] = Field(default=None, ge=0)
    per_km_rate: Optional[int] = Field(default=None, ge=0)
    min_delivery_fee: Optional[int] = Field(default=None, ge=0)
    max_service_distance_km: Optional[str] = None
    courier_service_rate: Optional[str] = None
    courier_fee_beneficiary: Optional[str] = None


# ----------------- Health -----------------
@app.get("/health")
def health():
    return {"status": "ok", "service": "ZaaminEats API", "demo_mode": settings.demo_mode}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(select(func.count(Restaurant.id)))
    return {"status": "ready", "database": "connected"}


# ----------------- Auth -----------------
@app.post("/api/v1/auth/register")
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if not settings.demo_mode and settings.netlify_identity_site_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ro'yxatdan o'tish Netlify Identity orqali amalga oshiriladi.",
        )
    email = body.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu email allaqachon ro'yxatdan o'tgan.")

    user = User(
        email=email,
        full_name=body.full_name.strip(),
        phone=body.phone.strip() if body.phone else None,
        password_hash=hash_password(body.password),
        identity_provider="local_demo",
        role="CUSTOMER",  # Strict: every new user starts as CUSTOMER
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_local_access_token(user.id, user.email, user.full_name, [user.role])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user),
    }


@app.post("/api/v1/auth/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.strip().lower()))
    if not user or not user.password_hash or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email yoki parol noto'g'ri.")
    token = create_local_access_token(user.id, user.email, user.full_name, [user.role])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user),
    }


@app.get("/api/v1/auth/me")
def get_me(user: User = Depends(get_current_user)):
    return _serialize_user(user)


@app.post("/api/v1/auth/request-role")
def request_role(
    body: RoleRequestBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    requested = body.requested_role.upper()
    if requested not in {"RESTAURANT", "COURIER"}:
        raise HTTPException(status_code=400, detail="Faqat RESTAURANT yoki COURIER rolini so'rash mumkin.")
    user.pending_role_request = requested
    _append_audit(db, user.id, user.role, "ROLE_REQUESTED", "USER", user.id, f"{requested} roli so'raldi")
    db.commit()
    return {"message": f"{requested} roli uchun so'rov admin tasdig'iga yuborildi.", "user": _serialize_user(user)}


def _serialize_user(u: User) -> Dict[str, Any]:
    return {
        "id": u.id,
        "email": u.email,
        "full_name": u.full_name,
        "phone": u.phone,
        "role": u.role,
        "pending_role_request": u.pending_role_request,
        "identity_provider": u.identity_provider,
        "is_active": u.is_active,
    }


# ----------------- Restaurants & Catalog -----------------
@app.get("/api/v1/restaurants")
def list_restaurants(
    q: str = Query(default=""),
    cuisine: str = Query(default=""),
    open_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    stmt = select(Restaurant).where(Restaurant.approval_status == "APPROVED")
    if cuisine and cuisine != "Hammasi":
        stmt = stmt.where(Restaurant.cuisine == cuisine)
    if open_only:
        stmt = stmt.where(Restaurant.is_open.is_(True))
    restaurants = list(db.scalars(stmt.order_by(desc(Restaurant.is_featured), desc(Restaurant.rating))))
    if q.strip():
        needle = q.strip().lower()
        restaurants = [
            r for r in restaurants if needle in r.name.lower() or needle in r.cuisine.lower() or needle in r.description.lower()
        ]
    return {"items": [_serialize_restaurant_summary(r) for r in restaurants], "total": len(restaurants)}


@app.get("/api/v1/restaurants/{slug_or_id}")
def get_restaurant(slug_or_id: str, db: Session = Depends(get_db)):
    stmt = (
        select(Restaurant)
        .options(selectinload(Restaurant.categories).selectinload(MenuCategory.items))
        .where((Restaurant.slug == slug_or_id) | (Restaurant.id == slug_or_id))
    )
    rest = db.scalar(stmt)
    if not rest:
        raise HTTPException(status_code=404, detail="Restoran topilmadi.")
    data = _serialize_restaurant_summary(rest)
    data["categories"] = [
        {
            "id": cat.id,
            "name": cat.name,
            "sort_order": cat.sort_order,
            "items": [
                {
                    "id": item.id,
                    "name": item.name,
                    "description": item.description,
                    "price_uzs": item.price_uzs,
                    "image_url": item.image_url,
                    "is_available": item.is_available,
                }
                for item in sorted(cat.items, key=lambda x: x.sort_order)
            ],
        }
        for cat in sorted(rest.categories, key=lambda x: x.sort_order)
    ]
    return data


def _serialize_restaurant_summary(r: Restaurant) -> Dict[str, Any]:
    return {
        "id": r.id,
        "slug": r.slug,
        "name": r.name,
        "cuisine": r.cuisine,
        "description": r.description,
        "address": r.address,
        "lat": r.lat,
        "lng": r.lng,
        "rating": r.rating,
        "review_count": r.review_count,
        "prep_minutes": r.prep_minutes,
        "delivery_eta": r.delivery_eta,
        "min_order_uzs": r.min_order_uzs,
        "price_tier": r.price_tier,
        "hours": r.hours,
        "cover_url": r.cover_url,
        "tags": r.tags,
        "is_featured": r.is_featured,
        "is_open": r.is_open,
        "is_demo": r.is_demo,
        "approval_status": r.approval_status,
    }


# ----------------- Pricing Quote -----------------
@app.post("/api/v1/pricing/quote")
def quote_price(body: QuoteRequest, db: Session = Depends(get_db)):
    rest = db.scalar(select(Restaurant).where((Restaurant.id == body.restaurant_id) | (Restaurant.slug == body.restaurant_id)))
    if not rest:
        raise HTTPException(status_code=404, detail="Restoran topilmadi.")
    if not body.items:
        raise HTTPException(status_code=400, detail="Savat bo'sh.")

    subtotal = 0
    for cart_item in body.items:
        item = db.get(MenuItem, cart_item.menu_item_id)
        if not item or item.restaurant_id != rest.id:
            raise HTTPException(status_code=400, detail="Bir buyurtmada faqat bitta restoran taomlari bo'lishi mumkin.")
        if not item.is_available:
            raise HTTPException(status_code=400, detail=f"'{item.name}' hozircha mavjud emas.")
        subtotal += item.price_uzs * cart_item.quantity

    rule = db.scalar(select(PricingRule).where(PricingRule.key == "default"))
    cfg = _pricing_config_from_rule(rule)
    dist = estimate_demo_route_km(rest.lat, rest.lng, body.delivery_lat, body.delivery_lng)
    try:
        snapshot = calculate_order_price(subtotal, dist, body.vehicle_type, cfg, distance_source="DEMO_ESTIMATE")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return snapshot.to_dict()


# ----------------- Orders -----------------
@app.post("/api/v1/orders", status_code=201)
async def create_order(
    body: CreateOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rest = db.scalar(select(Restaurant).where((Restaurant.id == body.restaurant_id) | (Restaurant.slug == body.restaurant_id)))
    if not rest or not rest.is_open:
        raise HTTPException(status_code=400, detail="Restoran topilmadi yoki hozir yopiq.")
    if not body.items:
        raise HTTPException(status_code=400, detail="Savat bo'sh.")

    resolved_items = []
    subtotal = 0
    for cart_item in body.items:
        item = db.get(MenuItem, cart_item.menu_item_id)
        if not item or item.restaurant_id != rest.id:
            raise HTTPException(status_code=400, detail="Bir buyurtmada faqat bitta restoran taomlari bo'lishi mumkin.")
        if not item.is_available:
            raise HTTPException(status_code=400, detail=f"'{item.name}' hozircha mavjud emas.")
        line_total = item.price_uzs * cart_item.quantity
        subtotal += line_total
        resolved_items.append((item, cart_item.quantity, line_total))

    rule = db.scalar(select(PricingRule).where(PricingRule.key == "default"))
    cfg = _pricing_config_from_rule(rule)
    dist = estimate_demo_route_km(rest.lat, rest.lng, body.delivery_lat, body.delivery_lng)
    snapshot = calculate_order_price(subtotal, dist, body.vehicle_type, cfg, distance_source="DEMO_ESTIMATE")
    ensure_payment_excluded(snapshot.payment_status)

    order_number = f"ZE-{secrets.randbelow(900000) + 100000}"
    order = Order(
        order_number=order_number,
        customer_id=user.id,
        restaurant_id=rest.id,
        status=RESTAURANT_PENDING,
        payment_status="NOT_CONFIGURED",
        version=1,
        delivery_address=body.delivery_address.strip(),
        delivery_notes=body.delivery_notes.strip(),
        delivery_lat=body.delivery_lat,
        delivery_lng=body.delivery_lng,
        food_subtotal_uzs=snapshot.food_subtotal,
        customer_total_uzs=snapshot.customer_total,
        price_snapshot=snapshot.to_dict(),
        is_demo=True,
        auto_demo=bool(body.auto_demo and settings.auto_demo_enabled and rest.is_demo),
    )
    db.add(order)
    db.flush()

    for item, qty, line_total in resolved_items:
        db.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=item.id,
                name_snapshot=item.name,
                unit_price_uzs=item.price_uzs,
                quantity=qty,
                line_total_uzs=line_total,
            )
        )

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status="CREATED",
            to_status=RESTAURANT_PENDING,
            actor_role="CUSTOMER",
            actor_id=user.id,
            reason="Demo: to'lov olinmaydi. Buyurtma restoranga yuborildi.",
        )
    )
    db.commit()
    db.refresh(order)

    if order.auto_demo:
        task = asyncio.create_task(_run_auto_demo_progression(order.id))
        _active_demo_tasks[order.id] = task

    return _serialize_order(db, order)


@app.get("/api/v1/orders")
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.history))
        .order_by(desc(Order.created_at))
        .limit(100)
    )
    if user.role in ADMIN_ROLES:
        pass
    elif user.role == "RESTAURANT":
        rest_ids = list(db.scalars(select(Restaurant.id).where(Restaurant.owner_user_id == user.id)))
        stmt = stmt.where(Order.restaurant_id.in_(rest_ids))
    elif user.role == "COURIER":
        cp = db.scalar(select(CourierProfile).where(CourierProfile.user_id == user.id))
        if cp:
            stmt = stmt.where((Order.courier_id == cp.id) | (Order.status == READY_FOR_PICKUP))
        else:
            return {"items": []}
    else:
        stmt = stmt.where(Order.customer_id == user.id)

    orders = list(db.scalars(stmt))
    return {"items": [_serialize_order(db, o) for o in orders]}


@app.get("/api/v1/orders/{order_id}")
def get_order(order_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.scalar(
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.history))
        .where(Order.id == order_id)
    )
    if not order:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi.")
    _authorize_order_access(db, order, user)
    return _serialize_order(db, order)


@app.post("/api/v1/orders/{order_id}/transition")
def transition_order(
    order_id: str,
    body: TransitionBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi.")
    _authorize_order_access(db, order, user)

    if body.expected_version is not None and body.expected_version != order.version:
        raise HTTPException(status_code=409, detail="Buyurtma holati boshqa foydalanuvchi tomonidan yangilangan.")

    try:
        validate_transition(order.status, body.to_status, user.role, body.reason)
    except TransitionError as exc:
        raise HTTPException(status_code=400, detail=exc.message) from exc

    prev = order.status
    order.status = body.to_status
    order.version += 1
    order.updated_at = _utcnow()
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=body.to_status,
            actor_role=user.role,
            actor_id=user.id,
            reason=body.reason,
        )
    )
    _append_audit(db, user.id, user.role, "ORDER_TRANSITION", "ORDER", order.id, body.reason, {"from": prev, "to": body.to_status})
    db.commit()
    db.refresh(order)
    return _serialize_order(db, order)


@app.get("/api/v1/orders/{order_id}/events")
async def stream_order_events(order_id: str):
    """Server-Sent Events stream for live order status updates."""
    async def event_gen() -> AsyncGenerator[str, None]:
        last_version = -1
        for _ in range(120):
            db = SessionLocal()
            try:
                order = db.get(Order, order_id)
                if not order:
                    yield f"data: {json.dumps({'error': 'not_found'})}\n\n"
                    return
                if order.version != last_version:
                    last_version = order.version
                    payload = {
                        "id": order.id,
                        "status": order.status,
                        "status_label_uz": STATE_LABELS_UZ.get(order.status, order.status),
                        "version": order.version,
                        "courier_id": order.courier_id,
                        "payment_status": order.payment_status,
                    }
                    yield f"data: {json.dumps(payload)}\n\n"
                    if order.status in {DELIVERED, "CANCELLED", "REJECTED"}:
                        return
            finally:
                db.close()
            await asyncio.sleep(2)

    return StreamingResponse(event_gen(), media_type="text/event-stream")


def _authorize_order_access(db: Session, order: Order, user: User) -> None:
    if user.role in ADMIN_ROLES:
        return
    if order.customer_id == user.id:
        return
    if user.role == "RESTAURANT":
        rest = db.get(Restaurant, order.restaurant_id)
        if rest and rest.owner_user_id == user.id:
            return
    if user.role == "COURIER":
        cp = db.scalar(select(CourierProfile).where(CourierProfile.user_id == user.id))
        if cp and (order.courier_id == cp.id or order.status == READY_FOR_PICKUP):
            return
    raise HTTPException(status_code=403, detail="Ushbu buyurtmaga kirish huquqingiz yo'q.")


def _serialize_order(db: Session, order: Order) -> Dict[str, Any]:
    rest = db.get(Restaurant, order.restaurant_id)
    courier = db.get(CourierProfile, order.courier_id) if order.courier_id else None
    return {
        "id": order.id,
        "order_number": order.order_number,
        "status": order.status,
        "status_label_uz": STATE_LABELS_UZ.get(order.status, order.status),
        "payment_status": order.payment_status,
        "version": order.version,
        "restaurant": {"id": rest.id, "name": rest.name, "slug": rest.slug} if rest else None,
        "courier": {
            "id": courier.id,
            "full_name": courier.full_name,
            "vehicle_type": courier.vehicle_type,
            "rating": courier.rating,
        }
        if courier
        else None,
        "delivery_address": order.delivery_address,
        "delivery_notes": order.delivery_notes,
        "food_subtotal_uzs": order.food_subtotal_uzs,
        "customer_total_uzs": order.customer_total_uzs,
        "price_snapshot": order.price_snapshot,
        "is_demo": order.is_demo,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "id": it.id,
                "menu_item_id": it.menu_item_id,
                "name": it.name_snapshot,
                "unit_price_uzs": it.unit_price_uzs,
                "quantity": it.quantity,
                "line_total_uzs": it.line_total_uzs,
            }
            for it in order.items
        ],
        "history": [
            {
                "from_status": h.from_status,
                "to_status": h.to_status,
                "label_uz": STATE_LABELS_UZ.get(h.to_status, h.to_status),
                "actor_role": h.actor_role,
                "reason": h.reason,
                "created_at": h.created_at.isoformat(),
            }
            for h in sorted(order.history, key=lambda x: x.created_at)
        ],
    }


# ----------------- Reviews & Support -----------------
@app.post("/api/v1/orders/{order_id}/review", status_code=201)
def create_review(
    order_id: str,
    body: ReviewBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order or order.customer_id != user.id:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi.")
    if order.status != DELIVERED:
        raise HTTPException(status_code=400, detail="Faqat yetkazib berilgan buyurtmani baholash mumkin.")
    if db.scalar(select(Review).where(Review.order_id == order.id)):
        raise HTTPException(status_code=409, detail="Bu buyurtma uchun baho allaqachon qoldirilgan.")
    review = Review(
        order_id=order.id,
        restaurant_id=order.restaurant_id,
        customer_id=user.id,
        rating=body.rating,
        comment=body.comment.strip(),
    )
    db.add(review)
    db.commit()
    return {"id": review.id, "rating": review.rating, "comment": review.comment}


@app.post("/api/v1/support", status_code=201)
def create_support_case(
    body: SupportBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = SupportCase(
        user_id=user.id,
        order_id=body.order_id,
        subject=body.subject.strip(),
        message=body.message.strip(),
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return {"id": case.id, "status": case.status, "subject": case.subject}


# ----------------- Admin Panel APIs -----------------
@app.get("/api/v1/admin/overview")
def admin_overview(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_orders = db.scalar(select(func.count(Order.id))) or 0
    active_orders = db.scalar(select(func.count(Order.id)).where(Order.status.notin_([DELIVERED, "CANCELLED", "REJECTED"]))) or 0
    online_couriers = db.scalar(select(func.count(CourierProfile.id)).where(CourierProfile.availability == "ONLINE", CourierProfile.verified.is_(True))) or 0
    restaurants_count = db.scalar(select(func.count(Restaurant.id)).where(Restaurant.approval_status == "APPROVED")) or 0
    pending_role_requests = db.scalar(select(func.count(User.id)).where(User.pending_role_request.is_not(None))) or 0
    order_value = db.scalar(select(func.coalesce(func.sum(Order.customer_total_uzs), 0))) or 0
    return {
        "environment": "DEMO",
        "total_orders": total_orders,
        "active_orders": active_orders,
        "online_couriers": online_couriers,
        "active_restaurants": restaurants_count,
        "pending_role_requests": pending_role_requests,
        "demo_order_value_uzs": int(order_value),
        "payment_status": "NOT_CONFIGURED",
    }


@app.get("/api/v1/admin/users")
def admin_list_users(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = list(db.scalars(select(User).order_by(desc(User.created_at)).limit(200)))
    return {"items": [_serialize_user(u) for u in users]}


@app.post("/api/v1/admin/users/{user_id}/approve-role")
def admin_approve_role(
    user_id: str,
    body: ApproveRoleBody,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi.")
    new_role = body.role.upper()
    if new_role not in {"CUSTOMER", "RESTAURANT", "COURIER", "OPERATIONS_ADMIN", "SUPPORT_AGENT", "CATALOG_MANAGER", "ANALYST"}:
        raise HTTPException(status_code=400, detail="Noto'g'ri rol.")
    old_role = target.role
    target.role = new_role
    target.pending_role_request = None
    _append_audit(
        db,
        admin.id,
        admin.role,
        "ROLE_APPROVED",
        "USER",
        target.id,
        body.reason,
        {"old_role": old_role, "new_role": new_role},
    )
    db.commit()
    return {"user": _serialize_user(target)}


@app.get("/api/v1/admin/pricing")
def admin_get_pricing(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    rule = db.scalar(select(PricingRule).where(PricingRule.key == "default"))
    cfg = _pricing_config_from_rule(rule)
    return {
        "food_service_rate": str(cfg.food_service_rate),
        "starting_delivery_fee": cfg.starting_delivery_fee,
        "per_km_rate": cfg.per_km_rate,
        "min_delivery_fee": cfg.min_delivery_fee,
        "max_service_distance_km": str(cfg.max_service_distance_km),
        "courier_service_rate": str(cfg.courier_service_rate),
        "courier_fee_beneficiary": cfg.courier_fee_beneficiary,
        "calculation_version": cfg.calculation_version,
    }


@app.patch("/api/v1/admin/pricing")
def admin_update_pricing(
    body: PricingUpdateBody,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rule = db.scalar(select(PricingRule).where(PricingRule.key == "default"))
    if not rule:
        rule = PricingRule(key="default")
        db.add(rule)
        db.flush()
    for field_name, val in body.model_dump(exclude_none=True).items():
        setattr(rule, field_name, val)
    _append_audit(db, admin.id, admin.role, "PRICING_UPDATED", "PRICING_RULE", rule.key, "Admin tarifni yangiladi", body.model_dump(exclude_none=True))
    db.commit()
    return admin_get_pricing(admin, db)


@app.get("/api/v1/admin/couriers")
def admin_list_couriers(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    couriers = list(db.scalars(select(CourierProfile)))
    return {
        "items": [
            {
                "id": c.id,
                "full_name": c.full_name,
                "vehicle_type": c.vehicle_type,
                "verified": c.verified,
                "availability": c.availability,
                "rating": c.rating,
                "completion_rate": c.completion_rate,
                "completed_today": c.completed_today,
            }
            for c in couriers
        ]
    }


@app.get("/api/v1/admin/audit")
def admin_audit_logs(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    logs = list(db.scalars(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(200)))
    return {
        "items": [
            {
                "id": l.id,
                "actor_role": l.actor_role,
                "action": l.action,
                "target_type": l.target_type,
                "target_id": l.target_id,
                "reason": l.reason,
                "metadata": l.metadata_json,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    }
