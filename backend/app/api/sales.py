from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.offer import OfferModel
from app.models.sale import SaleModel
from app.schemas import Sale, SaleCreate, SaleStatusUpdate

router = APIRouter(prefix="/sales", tags=["sales"])

def to_schema(x: SaleModel) -> Sale:
    return Sale(
        id=x.id, offer_id=x.offer_id, quantity_kg=x.quantity_kg,
        price_per_kg=x.price_per_kg, total_value=x.total_value,
        status=x.status, delivery_status=x.delivery_status,
        notes=x.notes, created_at=x.created_at, updated_at=x.updated_at,
    )

@router.get("", response_model=list[Sale])
def list_sales(status: str | None = None, db: Session = Depends(get_db)):
    q = db.query(SaleModel)
    if status:
        q = q.filter(SaleModel.status == status)
    return [to_schema(x) for x in q.order_by(SaleModel.created_at.desc()).all()]

@router.post("", response_model=Sale, status_code=201)
def create_sale(payload: SaleCreate, db: Session = Depends(get_db)):
    offer = db.get(OfferModel, payload.offer_id)
    if not offer:
        raise HTTPException(400, "Offer not found")
    if offer.status != "accepted":
        raise HTTPException(400, "Only accepted offers can become sales")
    if db.query(SaleModel).filter(SaleModel.offer_id == offer.id).first():
        raise HTTPException(409, "Sale already exists for this offer")
    if payload.quantity_kg > offer.quantity_kg:
        raise HTTPException(400, "Sale quantity exceeds accepted offer")
    total = round(payload.quantity_kg * payload.price_per_kg, 2)
    x = SaleModel(
        id=f"SA-{uuid4().hex[:8].upper()}",
        offer_id=payload.offer_id,
        quantity_kg=payload.quantity_kg,
        price_per_kg=payload.price_per_kg,
        total_value=total,
        status=payload.status,
        delivery_status=payload.delivery_status,
        notes=payload.notes,
    )
    db.add(x)
    db.commit()
    db.refresh(x)
    return to_schema(x)

@router.patch("/{sale_id}/status", response_model=Sale)
def update_sale_status(sale_id: str, payload: SaleStatusUpdate, db: Session = Depends(get_db)):
    x = db.get(SaleModel, sale_id)
    if not x:
        raise HTTPException(404, "Sale not found")
    allowed_status = {"agreed", "cancelled", "completed"}
    allowed_delivery = {"pending", "scheduled", "in_transit", "delivered"}
    if payload.status is not None:
        if payload.status not in allowed_status:
            raise HTTPException(400, "Invalid sale status")
        x.status = payload.status
    if payload.delivery_status is not None:
        if payload.delivery_status not in allowed_delivery:
            raise HTTPException(400, "Invalid delivery status")
        x.delivery_status = payload.delivery_status
    if x.delivery_status == "delivered":
        x.status = "completed"
    db.commit()
    db.refresh(x)
    return to_schema(x)
