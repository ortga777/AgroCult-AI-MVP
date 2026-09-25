from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from app.models.parcel import Base

class IrrigationModel(Base):
    __tablename__ = "irrigation"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    parcel_id: Mapped[str] = mapped_column(ForeignKey("parcels.id"), nullable=False, index=True)
    water_source: Mapped[str | None] = mapped_column(String(120), nullable=True)
    system_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    available_liters_day: Mapped[float | None] = mapped_column(Float, nullable=True)
    required_liters_day: Mapped[float | None] = mapped_column(Float, nullable=True)
    storage_liters: Mapped[float | None] = mapped_column(Float, nullable=True)
    area_served_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
