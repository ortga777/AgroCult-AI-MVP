from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.models.parcel import ParcelModel
from app.models.producer import ProducerModel
from app.models.production import ProductionCycleModel
from app.models.market import BuyerModel
from app.models.sale import SaleModel
from app.models.logistics import LogisticsModel
from app.models.impact import ImpactSnapshotModel
from app.schemas import ImpactSummary, ImpactSnapshot

router = APIRouter(prefix="/impact", tags=["impact"])

def calculate(db: Session) -> dict:
    parcels = db.query(ParcelModel).filter(ParcelModel.area_hectares > 0).all()
    productions = db.query(ProductionCycleModel).all()
    completed = db.query(SaleModel).filter(SaleModel.status == "completed").all()
    logistics = db.query(LogisticsModel).all()

    production_kg = sum((p.actual_quantity_kg or 0) for p in productions)
    commercialized_kg = sum(s.quantity_kg for s in completed)
    sales_value = sum(s.total_value for s in completed)
    logistics_loss_kg = sum(x.loss_quantity_kg or 0 for x in logistics)

    return {
        "period": "all-time",
        "hectares_activated": round(sum(p.area_hectares for p in parcels), 2),
        "producers": db.query(func.count(ProducerModel.id)).scalar() or 0,
        "youth_producers": 0,
        "women_producers": 0,
        "production_kg": round(production_kg, 2),
        "commercialized_kg": round(commercialized_kg, 2),
        "sales_value": round(sales_value, 2),
        "logistics_loss_kg": round(logistics_loss_kg, 2),
        "buyers": db.query(func.count(BuyerModel.id)).scalar() or 0,
        "completed_sales": len(completed),
    }

@router.get("/summary", response_model=ImpactSummary)
def impact_summary(db: Session = Depends(get_db)):
    data = calculate(db)
    return ImpactSummary(**data, calculated_at=datetime.now(timezone.utc))

@router.post("/snapshots", response_model=ImpactSnapshot, status_code=201)
def create_snapshot(db: Session = Depends(get_db)):
    data = calculate(db)
    x = ImpactSnapshotModel(
        id=f"IM-{uuid4().hex[:8].upper()}",
        **data,
    )
    db.add(x)
    db.commit()
    db.refresh(x)
    return ImpactSnapshot(**data, calculated_at=x.created_at, id=x.id, created_at=x.created_at)

@router.get("/snapshots", response_model=list[ImpactSnapshot])
def list_snapshots(db: Session = Depends(get_db)):
    items = db.query(ImpactSnapshotModel).order_by(ImpactSnapshotModel.created_at.desc()).all()
    return [
        ImpactSnapshot(
            id=x.id, period=x.period,
            hectares_activated=x.hectares_activated,
            producers=x.producers,
            youth_producers=x.youth_producers,
            women_producers=x.women_producers,
            production_kg=x.production_kg,
            commercialized_kg=x.commercialized_kg,
            sales_value=x.sales_value,
            logistics_loss_kg=x.logistics_loss_kg,
            buyers=x.buyers,
            completed_sales=x.completed_sales,
            calculated_at=x.created_at,
            created_at=x.created_at,
        )
        for x in items
    ]
