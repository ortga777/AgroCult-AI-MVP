from datetime import datetime, timezone
from sqlalchemy import Float, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from geoalchemy2 import Geometry

class Base(DeclarativeBase):
    pass

class ParcelModel(Base):
    __tablename__ = "parcels"
    __table_args__ = (Index("ix_parcels_location_gist", "location", postgresql_using="gist"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True, default="ORG-LEGACY")
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location: Mapped[object] = mapped_column(Geometry(geometry_type="POINT", srid=4326), nullable=True)
    area_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    crop: Mapped[str | None] = mapped_column(String(80), nullable=True)
    soil_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    water_source: Mapped[str | None] = mapped_column(String(120), nullable=True)
    producer_id: Mapped[str | None] = mapped_column(ForeignKey("producers.id"), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
