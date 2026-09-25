from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.offer import OfferModel
from app.models.sale import SaleModel
from app.models.organization import UserModel
from app.schemas import Sale, SaleCreate, SaleStatusUpdate
from app.services.auth import get_current_user

router=APIRouter(prefix="/sales",tags=["sales"])
def to_schema(x):
    return Sale(id=x.id,offer_id=x.offer_id,quantity_kg=x.quantity_kg,price_per_kg=x.price_per_kg,total_value=x.total_value,status=x.status,delivery_status=x.delivery_status,notes=x.notes,created_at=x.created_at,updated_at=x.updated_at)

@router.get("",response_model=list[Sale])
def list_sales(status:str|None=None,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    q=db.query(SaleModel).filter(SaleModel.organization_id==user.organization_id)
    if status:q=q.filter(SaleModel.status==status)
    return [to_schema(x) for x in q.order_by(SaleModel.created_at.desc()).all()]

@router.post("",response_model=Sale,status_code=201)
def create_sale(payload:SaleCreate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    offer=db.query(OfferModel).filter(OfferModel.id==payload.offer_id,OfferModel.organization_id==user.organization_id).first()
    if not offer:raise HTTPException(404,"Offer not found")
    if offer.status!="accepted":raise HTTPException(400,"Only accepted offers can become sales")
    if db.query(SaleModel).filter(SaleModel.offer_id==offer.id,SaleModel.organization_id==user.organization_id).first():raise HTTPException(409,"Sale already exists for this offer")
    if payload.quantity_kg>offer.quantity_kg:raise HTTPException(400,"Sale quantity exceeds accepted offer")
    x=SaleModel(id=f"SA-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,offer_id=payload.offer_id,quantity_kg=payload.quantity_kg,price_per_kg=payload.price_per_kg,total_value=round(payload.quantity_kg*payload.price_per_kg,2),status=payload.status,delivery_status=payload.delivery_status,notes=payload.notes)
    db.add(x);db.commit();db.refresh(x);return to_schema(x)

@router.patch("/{sale_id}/status",response_model=Sale)
def update_sale_status(sale_id:str,payload:SaleStatusUpdate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    x=db.query(SaleModel).filter(SaleModel.id==sale_id,SaleModel.organization_id==user.organization_id).first()
    if not x:raise HTTPException(404,"Sale not found")
    if payload.status is not None:
        if payload.status not in {"agreed","cancelled","completed"}:raise HTTPException(400,"Invalid sale status")
        x.status=payload.status
    if payload.delivery_status is not None:
        if payload.delivery_status not in {"pending","scheduled","in_transit","delivered"}:raise HTTPException(400,"Invalid delivery status")
        x.delivery_status=payload.delivery_status
    if x.delivery_status=="delivered":x.status="completed"
    db.commit();db.refresh(x);return to_schema(x)
