from datetime import date, datetime
from pydantic import BaseModel, Field

class ParcelCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    area_hectares: float = Field(gt=0, le=100000)
    crop: str | None = None
    soil_type: str | None = None
    water_source: str | None = None

class Parcel(ParcelCreate):
    id: str

class WeatherPoint(BaseModel):
    time: datetime
    temperature_c: float | None = None
    precipitation_mm: float | None = None
    wind_kmh: float | None = None
    humidity_pct: float | None = None
    et0_mm: float | None = None

class Risk(BaseModel):
    type: str
    level: str
    title: str
    message: str
    evidence: dict

class Suitability(BaseModel):
    crop: str
    score: int
    class_name: str
    factors: list[str]

class Analysis(BaseModel):
    parcel_id: str
    source: str
    generated_at: datetime
    risks: list[Risk]
    suitability: list[Suitability]

class ClimateDaily(BaseModel):
    day: date
    temperature_min_c: float | None = None
    temperature_mean_c: float | None = None
    temperature_max_c: float | None = None
    precipitation_mm: float | None = None
    et0_mm: float | None = None

class PlantingWindow(BaseModel):
    crop: str
    score: int
    window_start: date | None = None
    window_end: date | None = None
    method: str
    note: str
