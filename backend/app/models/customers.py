from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import IdMixin, TimestampMixin


class CustomerProfile(IdMixin, TimestampMixin):
    __tablename__ = "customer_profiles"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False)
    default_address_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notifications_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CustomerAddress(IdMixin, TimestampMixin):
    __tablename__ = "customer_addresses"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    label: Mapped[str] = mapped_column(String(80), nullable=False)
    city: Mapped[str] = mapped_column(String(80), default="Zomin", nullable=False)
    street: Mapped[str] = mapped_column(String(200), nullable=False)
    building: Mapped[str | None] = mapped_column(String(40), nullable=True)
    apartment: Mapped[str | None] = mapped_column(String(40), nullable=True)
    landmark: Mapped[str | None] = mapped_column(String(200), nullable=True)
    delivery_notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CustomerFavorite(IdMixin, TimestampMixin):
    __tablename__ = "customer_favorites"
    __table_args__ = (UniqueConstraint("user_id", "restaurant_id", name="uq_customer_favorite"),)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    restaurant_id: Mapped[int] = mapped_column(ForeignKey("restaurants.id", ondelete="CASCADE"), index=True, nullable=False)
