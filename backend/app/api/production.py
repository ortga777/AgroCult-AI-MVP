from datetime import date
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.db import get_db
from app.models.organization import UserModel
from app.models.parcel import ParcelModel
from app.models.producer import ProducerModel
from app.models.production import ProductionCycleModel
from app.schemas import ProductionCycle, ProductionCycleCreate, ProductionStatusUpdate
from app.services.production_metrics import loss_rate_percent, productivity_kg_per_hectare

router = APIRouter(prefix="/production", tags=["production"])

ALLOWED_STATUS = {"planned", "planted", "growing", "harvested", "closed"}
STATUS_FLOW = {
    "planned": {"planted"},
    "planted": {"growing", "harvested"},
    "growing": {"harvested"},
    "harvested": {"closed"},
    "closed": set(),
}


def to_schema(p: ProductionCycleModel) -> ProductionCycle:
    return ProductionCycle(
        id=p.id, parcel_id=p.parcel_id, producer_id=p.producer_id, crop=p.crop,
        campaign=p.campaign, planting_date=p.planting_date,
        expected_harvest_date=p.expected_harvest_date,
        area_cultivated_hectares=p.area_cultivated_hectares,
        expected_quantity_kg=p.expected_quantity_kg, actual_quantity_kg=p.actual_quantity_kg,
        losses_kg=p.losses_kg, status=p.status, notes=p.notes,
        productivity_kg_per_hectare=productivity_kg_per_hectare(p.actual_quantity_kg, p.area_cultivated_hectares),
        loss_rate_percent=loss_rate_percent(p.actual_quantity_kg, p.losses_kg),
        created_at=p.created_at, updated_at=p.updated_at,
    )


def get_production(production_id: str, organization_id: str, db: Session) -> ProductionCycleModel:
    p = (
        db.query(ProductionCycleModel)
        .filter(
            ProductionCycleModel.id == production_id,
            ProductionCycleModel.organization_id == organization_id,
        )
        .first()
    )
    if not p:
        raise HTTPException(404, "Production cycle not found")
    return p


@router.get("", response_model=list[ProductionCycle])
def list_production(parcel_id: str | None = None, producer_id: str | None = None,
                    db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    query = db.query(ProductionCycleModel).filter(ProductionCycleModel.organization_id == user.organization_id)
    if parcel_id:
        query = query.filter(ProductionCycleModel.parcel_id == parcel_id)
    if producer_id:
        query = query.filter(ProductionCycleModel.producer_id == producer_id)
    return [to_schema(p) for p in query.order_by(ProductionCycleModel.created_at.desc()).all()]


@router.post("", response_model=ProductionCycle, status_code=201)
def create_production(payload: ProductionCycleCreate, db: Session = Depends(get_db),
                      user: UserModel = Depends(get_current_user)):
    parcel = (
        db.query(ParcelModel)
        .filter(ParcelModel.id == payload.parcel_id, ParcelModel.organization_id == user.organization_id)
        .first()
    )
    if not parcel:
        raise HTTPException(400, "Parcel not found")
    if payload.status not in ALLOWED_STATUS:
        raise HTTPException(400, "Invalid production status")
    if payload.area_cultivated_hectares > parcel.area_hectares:
        raise HTTPException(400, "Cultivated area cannot exceed parcel area")
    if payload.producer_id:
        producer = (
            db.query(ProducerModel)
            .filter(ProducerModel.id == payload.producer_id, ProducerModel.organization_id == user.organization_id)
            .first()
        )
        if not producer:
            raise HTTPException(400, "Producer not found")
    if payload.producer_id and parcel.producer_id and payload.producer_id != parcel.producer_id:
        raise HTTPException(400, "Producer does not match parcel")
    p = ProductionCycleModel(
        id=f"CY-{uuid4().hex[:8].upper()}",
        organization_id=user.organization_id,
        **payload.model_dump(exclude={"producer_id"}),
        producer_id=payload.producer_id or parcel.producer_id,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return to_schema(p)


@router.get("/{production_id}", response_model=ProductionCycle)
def get_production_endpoint(production_id: str, db: Session = Depends(get_db),
                            user: UserModel = Depends(get_current_user)):
    return to_schema(get_production(production_id, user.organization_id, db))


@router.patch("/{production_id}/status", response_model=ProductionCycle)
def update_status(production_id: str, payload: ProductionStatusUpdate, db: Session = Depends(get_db),
                  user: UserModel = Depends(get_current_user)):
    p = get_production(production_id, user.organization_id, db)
    if payload.status not in ALLOWED_STATUS:
        raise HTTPException(400, "Invalid production status")
    if payload.status != p.status and payload.status not in STATUS_FLOW[p.status]:
        raise HTTPException(400, f"Invalid status transition: {p.status} -> {payload.status}")
    p.status = payload.status
    if payload.status == "harvested" and p.actual_quantity_kg is None:
        p.actual_quantity_kg = 0
    if payload.status == "closed" and p.actual_quantity_kg is None:
        raise HTTPException(400, "Actual harvested quantity is required before closing")
    db.commit()
    db.refresh(p)
    return to_schema(p)


@router.post("/{production_id}/harvest", response_model=ProductionCycle)
def record_harvest(production_id: str, quantity_kg: float, losses_kg: float = 0,
                   harvest_date: date | None = None, db: Session = Depends(get_db),
                   user: UserModel = Depends(get_current_user)):
    p = get_production(production_id, user.organization_id, db)
    if p.status not in {"planted", "growing", "harvested"}:
        raise HTTPException(400, "Harvest can only be recorded for an active production cycle")
    if quantity_kg < 0 or losses_kg < 0:
        raise HTTPException(400, "Quantities cannot be negative")
    p.actual_quantity_kg = (p.actual_quantity_kg or 0) + quantity_kg
    p.losses_kg = (p.losses_kg or 0) + losses_kg
    p.status = "harvested"
    if harvest_date and p.expected_harvest_date is None:
        p.expected_harvest_date = harvest_date
    db.commit()
    db.refresh(p)
    return to_schema(p)
