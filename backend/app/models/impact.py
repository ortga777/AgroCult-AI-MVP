from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.parcel import Base

class ImpactSnapshotModel(Base):
    __tablename__ = "impact_snapshots"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    period: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    hectares_activated: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    producers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    youth_producers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    women_producers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    production_kg: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    commercialized_kg: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    sales_value: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    logistics_loss_kg: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    buyers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_sales: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
