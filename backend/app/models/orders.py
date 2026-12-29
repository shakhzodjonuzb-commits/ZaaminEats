from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import IdMixin, TimestampMixin


class Order(IdMixin, TimestampMixin):
    __tablename__ = "orders"
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    restaurant_id: Mapped[int] = mapped_column(ForeignKey("restaurants.id"), index=True)
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(32), default="RESTAURANT_PENDING", index=True)
    version: Mapped[int] = mapped_column(default=1)
    address: Mapped[str] = mapped_column(String(250))
    items: Mapped[list] = mapped_column(JSON)    # immutable snapshot
    pricing: Mapped[dict] = mapped_column(JSON)  # immutable snapshot
    history: Mapped[list] = mapped_column(JSON)  # append-only
    payment_status: Mapped[str] = mapped_column(String(20), default="NOT_CONFIGURED")
