from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.parcel import Base

class LogisticsModel(Base):
    __tablename__ = "logistics"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    sale_id: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    pickup_location: Mapped[str | None] = mapped_column(String(240), nullable=True)
    delivery_location: Mapped[str | None] = mapped_column(String(240), nullable=True)
    distance_km: Mapped[float | None] = mapped_column(Float, nullable=True)
    transport_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    delivered_quantity_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    loss_quantity_kg: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="planned", index=True)
    tracking_reference: Mapped[str | None] = mapped_column(String(80), nullable=True, unique=True)
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
