from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from app.models.parcel import Base

class ProductionCycleModel(Base):
    __tablename__ = "production_cycles"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    organization_id: Mapped[str] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    parcel_id: Mapped[str] = mapped_column(ForeignKey("parcels.id"), nullable=False, index=True)
    producer_id: Mapped[str | None] = mapped_column(ForeignKey("producers.id"), nullable=True, index=True)
    crop: Mapped[str] = mapped_column(String(80), nullable=False)
    campaign: Mapped[str | None] = mapped_column(String(100), nullable=True)
    planting_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_harvest_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    area_cultivated_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    expected_quantity_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    actual_quantity_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    losses_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="planned")
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
