from datetime import date, datetime
from pydantic import BaseModel, Field

class ProducerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    phone: str | None = Field(default=None, max_length=40)
    province: str | None = Field(default=None, max_length=100)
    municipality: str | None = Field(default=None, max_length=100)
    producer_type: str = Field(default="individual", max_length=40)

class Producer(ProducerCreate):
    id: str

class ParcelCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    area_hectares: float = Field(gt=0, le=100000)
    crop: str | None = None
    soil_type: str | None = None
    water_source: str | None = None
    producer_id: str | None = None

class Parcel(ParcelCreate):
    id: str

class ProductionCycleCreate(BaseModel):
    parcel_id: str
    producer_id: str | None = None
    crop: str = Field(min_length=2, max_length=80)
    campaign: str | None = Field(default=None, max_length=100)
    planting_date: date | None = None
    expected_harvest_date: date | None = None
    area_cultivated_hectares: float = Field(gt=0, le=100000)
    expected_quantity_kg: float | None = Field(default=None, ge=0)
    actual_quantity_kg: float | None = Field(default=None, ge=0)
    losses_kg: float | None = Field(default=None, ge=0)
    status: str = Field(default="planned", max_length=30)
    notes: str | None = Field(default=None, max_length=1000)

class ProductionCycle(ProductionCycleCreate):
    id: str
    productivity_kg_per_hectare: float | None = None
    loss_rate_percent: float | None = None
    created_at: datetime
    updated_at: datetime

class ProductionStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=30)

class IrrigationCreate(BaseModel):
    parcel_id: str
    water_source: str | None = Field(default=None, max_length=120)
    system_type: str | None = Field(default=None, max_length=80)
    available_liters_day: float | None = Field(default=None, ge=0)
    required_liters_day: float | None = Field(default=None, ge=0)
    storage_liters: float | None = Field(default=None, ge=0)
    area_served_hectares: float = Field(gt=0, le=100000)
    active: bool = True
    notes: str | None = Field(default=None, max_length=1000)

class Irrigation(IrrigationCreate):
    id: str
    water_balance_percent: float | None = None
    status: str
    created_at: datetime
    updated_at: datetime

class Alert(BaseModel):
    id: str
    parcel_id: str
    alert_type: str
    level: str
    title: str
    message: str
    source: str
    evidence: dict
    status: str
    created_at: datetime
    valid_until: datetime | None = None

class AlertStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=20)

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


class BuyerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    phone: str | None = Field(default=None, max_length=40)
    province: str | None = Field(default=None, max_length=100)
    municipality: str | None = Field(default=None, max_length=100)
    buyer_type: str = Field(default="business", max_length=40)

class Buyer(BuyerCreate):
    id: str
    created_at: datetime

class MarketDemandCreate(BaseModel):
    buyer_id: str
    crop: str = Field(min_length=2, max_length=80)
    quantity_kg: float = Field(gt=0)
    target_price_per_kg: float | None = Field(default=None, ge=0)
    delivery_location: str | None = Field(default=None, max_length=200)
    status: str = Field(default="open", max_length=30)
    notes: str | None = Field(default=None, max_length=2000)

class MarketDemand(MarketDemandCreate):
    id: str
    created_at: datetime


class MarketOfferCreate(BaseModel):
    demand_id: str
    production_id: str
    quantity_kg: float = Field(gt=0)
    price_per_kg: float | None = Field(default=None, ge=0)
    status: str = Field(default="pending", max_length=30)
    note: str | None = Field(default=None, max_length=2000)

class MarketOffer(MarketOfferCreate):
    id: str
    created_at: datetime
    updated_at: datetime

class MarketOfferStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=30)


class SaleCreate(BaseModel):
    offer_id: str
    quantity_kg: float = Field(gt=0)
    price_per_kg: float = Field(ge=0)
    status: str = Field(default="agreed", max_length=30)
    delivery_status: str = Field(default="pending", max_length=30)
    notes: str | None = Field(default=None, max_length=2000)

class Sale(BaseModel):
    id: str
    offer_id: str
    quantity_kg: float
    price_per_kg: float
    total_value: float
    status: str
    delivery_status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime

class SaleStatusUpdate(BaseModel):
    status: str | None = Field(default=None, max_length=30)
    delivery_status: str | None = Field(default=None, max_length=30)

class LogisticsCreate(BaseModel):
    sale_id: str
    pickup_location: str | None = Field(default=None, max_length=240)
    delivery_location: str | None = Field(default=None, max_length=240)
    distance_km: float | None = Field(default=None, ge=0)
    transport_cost: float | None = Field(default=None, ge=0)
    quantity_kg: float = Field(gt=0)
    delivered_quantity_kg: float | None = Field(default=None, ge=0)
    loss_quantity_kg: float = Field(default=0, ge=0)
    status: str = Field(default="planned", max_length=30)
    tracking_reference: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=2000)

class Logistics(BaseModel):
    id: str
    sale_id: str
    pickup_location: str | None
    delivery_location: str | None
    distance_km: float | None
    transport_cost: float | None
    quantity_kg: float
    delivered_quantity_kg: float | None
    loss_quantity_kg: float
    loss_rate_percent: float
    status: str
    tracking_reference: str | None
    notes: str | None
    active: bool
    created_at: datetime
    updated_at: datetime

class LogisticsStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=30)

class ImpactSummary(BaseModel):
    period: str
    hectares_activated: float
    producers: int
    youth_producers: int
    women_producers: int
    production_kg: float
    commercialized_kg: float
    sales_value: float
    logistics_loss_kg: float
    buyers: int
    completed_sales: int
    calculated_at: datetime

class ImpactSnapshot(ImpactSummary):
    id: str
    created_at: datetime


class AuthRegister(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=8, max_length=128)
    organization_name: str = Field(min_length=2, max_length=160)

class AuthLogin(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=1, max_length=128)

class CurrentUser(BaseModel):
    id: str
    email: str
    full_name: str
    organization_id: str
    role: str

class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: CurrentUser
