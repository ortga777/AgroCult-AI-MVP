from datetime import date
from sqlalchemy import Date, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.models.parcel import Base

class ClimateDailyModel(Base):
    __tablename__ = "climate_daily"
    __table_args__ = (UniqueConstraint("parcel_id", "day", name="uq_climate_daily_parcel_day"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    parcel_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    day: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    temperature_min_c: Mapped[float | None] = mapped_column(Float)
    temperature_mean_c: Mapped[float | None] = mapped_column(Float)
    temperature_max_c: Mapped[float | None] = mapped_column(Float)
    precipitation_mm: Mapped[float | None] = mapped_column(Float)
    et0_mm: Mapped[float | None] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(80), nullable=False)
