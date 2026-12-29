from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Set, Tuple

# Order lifecycle states
CREATED = "CREATED"
RESTAURANT_PENDING = "RESTAURANT_PENDING"
ACCEPTED = "ACCEPTED"
PREPARING = "PREPARING"
READY_FOR_PICKUP = "READY_FOR_PICKUP"
WAITING_FOR_COURIER = "WAITING_FOR_COURIER"
COURIER_ASSIGNED = "COURIER_ASSIGNED"
PICKED_UP = "PICKED_UP"
ON_THE_WAY = "ON_THE_WAY"
DELIVERED = "DELIVERED"

REJECTED = "REJECTED"
CANCELLED = "CANCELLED"
DELIVERY_ISSUE = "DELIVERY_ISSUE"

ALL_STATES: Set[str] = {
    CREATED,
    RESTAURANT_PENDING,
    ACCEPTED,
    PREPARING,
    READY_FOR_PICKUP,
    WAITING_FOR_COURIER,
    COURIER_ASSIGNED,
    PICKED_UP,
    ON_THE_WAY,
    DELIVERED,
    REJECTED,
    CANCELLED,
    DELIVERY_ISSUE,
}

TERMINAL_STATES: Set[str] = {DELIVERED, REJECTED, CANCELLED}

# Payment exclusion invariant — NEVER allow PAID in this demo
ALLOWED_PAYMENT_STATUSES: Set[str] = {"NOT_CONFIGURED"}

# Uzbek labels for UI and audit messages
STATE_LABELS_UZ: Dict[str, str] = {
    CREATED: "Yaratildi",
    RESTAURANT_PENDING: "Restoran tasdig'ini kutmoqda",
    ACCEPTED: "Restoran qabul qildi",
    PREPARING: "Tayyorlanmoqda",
    READY_FOR_PICKUP: "Olib ketishga tayyor",
    WAITING_FOR_COURIER: "Kuryer qidirilmoqda",
    COURIER_ASSIGNED: "Kuryer biriktirildi",
    PICKED_UP: "Kuryer oldi",
    ON_THE_WAY: "Yo'lda",
    DELIVERED: "Yetkazib berildi",
    REJECTED: "Restoran rad etdi",
    CANCELLED: "Bekor qilindi",
    DELIVERY_ISSUE: "Yetkazish muammosi",
}

# Allowed transitions: (from_state, to_state) -> allowed actor roles
TRANSITIONS: Dict[Tuple[str, str], Set[str]] = {
    (CREATED, RESTAURANT_PENDING): {"SYSTEM", "CUSTOMER", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (RESTAURANT_PENDING, ACCEPTED): {"RESTAURANT", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (RESTAURANT_PENDING, REJECTED): {"RESTAURANT", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (RESTAURANT_PENDING, CANCELLED): {"CUSTOMER", "SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (ACCEPTED, PREPARING): {"RESTAURANT", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (ACCEPTED, CANCELLED): {"CUSTOMER", "SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (PREPARING, READY_FOR_PICKUP): {"RESTAURANT", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (PREPARING, CANCELLED): {"SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (READY_FOR_PICKUP, WAITING_FOR_COURIER): {"SYSTEM", "RESTAURANT", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (READY_FOR_PICKUP, COURIER_ASSIGNED): {"SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN", "COURIER"},
    (WAITING_FOR_COURIER, COURIER_ASSIGNED): {"SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN", "COURIER"},
    (WAITING_FOR_COURIER, CANCELLED): {"SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (COURIER_ASSIGNED, PICKED_UP): {"COURIER", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (COURIER_ASSIGNED, DELIVERY_ISSUE): {"COURIER", "SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (COURIER_ASSIGNED, WAITING_FOR_COURIER): {"SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (PICKED_UP, ON_THE_WAY): {"COURIER", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (PICKED_UP, DELIVERY_ISSUE): {"COURIER", "SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (ON_THE_WAY, DELIVERED): {"COURIER", "SYSTEM", "SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (ON_THE_WAY, DELIVERY_ISSUE): {"COURIER", "SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (DELIVERY_ISSUE, ON_THE_WAY): {"SUPER_ADMIN", "OPERATIONS_ADMIN", "SUPPORT_AGENT"},
    (DELIVERY_ISSUE, DELIVERED): {"SUPER_ADMIN", "OPERATIONS_ADMIN"},
    (DELIVERY_ISSUE, CANCELLED): {"SUPER_ADMIN", "OPERATIONS_ADMIN"},
}

REASON_REQUIRED_STATES: Set[str] = {REJECTED, CANCELLED, DELIVERY_ISSUE}


@dataclass(frozen=True)
class TransitionError(Exception):
    message: str


def validate_transition(
    from_state: str,
    to_state: str,
    actor_role: str,
    reason: str = "",
) -> None:
    if to_state not in ALL_STATES:
        raise TransitionError(f"Noma'lum buyurtma holati: {to_state}")

    allowed_actors = TRANSITIONS.get((from_state, to_state))
    if not allowed_actors:
        raise TransitionError(
            f"'{STATE_LABELS_UZ.get(from_state, from_state)}' holatidan "
            f"'{STATE_LABELS_UZ.get(to_state, to_state)}' holatiga o'tib bo'lmaydi."
        )

    role_upper = actor_role.upper()
    if role_upper not in allowed_actors:
        raise TransitionError(f"'{role_upper}' roli ushbu o'zgarishni bajarish huquqiga ega emas.")

    if to_state in REASON_REQUIRED_STATES and not (reason or "").strip():
        raise TransitionError(f"'{STATE_LABELS_UZ.get(to_state, to_state)}' holati uchun sabab kiritish majburiy.")


def ensure_payment_excluded(payment_status: str) -> None:
    if payment_status not in ALLOWED_PAYMENT_STATUSES:
        raise ValueError(
            "Demoda to'lov integratsiyasi o'chirilgan. To'lov holati faqat NOT_CONFIGURED bo'lishi mumkin."
        )
