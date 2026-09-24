from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.market import BuyerModel, MarketDemandModel
from app.schemas import Buyer, BuyerCreate, MarketDemand, MarketDemandCreate

router = APIRouter(prefix="/market", tags=["market"])

def buyer_schema(x: BuyerModel) -> Buyer:
    return Buyer(
        id=x.id, name=x.name, phone=x.phone, province=x.province,
        municipality=x.municipality, buyer_type=x.buyer_type, created_at=x.created_at
    )

def demand_schema(x: MarketDemandModel) -> MarketDemand:
    return MarketDemand(
        id=x.id, buyer_id=x.buyer_id, crop=x.crop, quantity_kg=x.quantity_kg,
        target_price_per_kg=x.target_price_per_kg, delivery_location=x.delivery_location,
        status=x.status, notes=x.notes, created_at=x.created_at
    )

@router.get("/buyers", response_model=list[Buyer])
def list_buyers(db: Session = Depends(get_db)):
    return [buyer_schema(x) for x in db.query(BuyerModel).order_by(BuyerModel.created_at.desc()).all()]

@router.post("/buyers", response_model=Buyer, status_code=201)
def create_buyer(payload: BuyerCreate, db: Session = Depends(get_db)):
    x = BuyerModel(id=f"BY-{uuid4().hex[:8].upper()}", **payload.model_dump())
    db.add(x)
    db.commit()
    db.refresh(x)
    return buyer_schema(x)

@router.get("/demands", response_model=list[MarketDemand])
def list_demands(crop: str | None = None, status: str | None = None, db: Session = Depends(get_db)):
    q = db.query(MarketDemandModel)
    if crop:
        q = q.filter(MarketDemandModel.crop == crop)
    if status:
        q = q.filter(MarketDemandModel.status == status)
    return [demand_schema(x) for x in q.order_by(MarketDemandModel.created_at.desc()).all()]

@router.post("/demands", response_model=MarketDemand, status_code=201)
def create_demand(payload: MarketDemandCreate, db: Session = Depends(get_db)):
    if not db.get(BuyerModel, payload.buyer_id):
        raise HTTPException(400, "Buyer not found")
    if payload.status not in {"open", "matched", "closed"}:
        raise HTTPException(400, "Invalid demand status")
    x = MarketDemandModel(id=f"DM-{uuid4().hex[:8].upper()}", **payload.model_dump())
    db.add(x)
    db.commit()
    db.refresh(x)
    return demand_schema(x)
