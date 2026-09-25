from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.logistics import LogisticsModel
from app.models.sale import SaleModel
from app.models.organization import UserModel
from app.schemas import Logistics, LogisticsCreate, LogisticsStatusUpdate
from app.services.auth import get_current_user
from app.services.production_metrics import loss_rate_percent

router=APIRouter(prefix="/logistics",tags=["logistics"])
def to_schema(x):
    return Logistics(id=x.id,sale_id=x.sale_id,pickup_location=x.pickup_location,delivery_location=x.delivery_location,distance_km=x.distance_km,
      transport_cost=x.transport_cost,quantity_kg=x.quantity_kg,delivered_quantity_kg=x.delivered_quantity_kg,loss_quantity_kg=x.loss_quantity_kg,
      loss_rate_percent=loss_rate_percent(x.delivered_quantity_kg or 0,x.loss_quantity_kg) or 0,status=x.status,tracking_reference=x.tracking_reference,
      notes=x.notes,active=x.active,created_at=x.created_at,updated_at=x.updated_at)

@router.get("",response_model=list[Logistics])
def list_logistics(status:str|None=None,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    q=db.query(LogisticsModel).filter(LogisticsModel.organization_id==user.organization_id)
    if status:q=q.filter(LogisticsModel.status==status)
    return [to_schema(x) for x in q.order_by(LogisticsModel.created_at.desc()).all()]

@router.post("",response_model=Logistics,status_code=201)
def create_logistics(payload:LogisticsCreate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    sale=db.query(SaleModel).filter(SaleModel.id==payload.sale_id,SaleModel.organization_id==user.organization_id).first()
    if not sale:raise HTTPException(404,"Sale not found")
    if sale.status!="agreed":raise HTTPException(400,"Only agreed sales can enter logistics")
    if db.query(LogisticsModel).filter(LogisticsModel.sale_id==sale.id,LogisticsModel.organization_id==user.organization_id).first():raise HTTPException(409,"Logistics record already exists for this sale")
    if payload.quantity_kg>sale.quantity_kg:raise HTTPException(400,"Logistics quantity exceeds sale quantity")
    if payload.delivered_quantity_kg is not None and payload.delivered_quantity_kg>payload.quantity_kg:raise HTTPException(400,"Delivered quantity cannot exceed shipped quantity")
    if payload.loss_quantity_kg>payload.quantity_kg:raise HTTPException(400,"Loss cannot exceed shipped quantity")
    x=LogisticsModel(id=f"LG-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,**payload.model_dump())
    db.add(x);db.commit();db.refresh(x);sale.delivery_status="scheduled" if x.status=="planned" else sale.delivery_status;db.commit();return to_schema(x)

@router.patch("/{logistics_id}/status",response_model=Logistics)
def update_logistics_status(logistics_id:str,payload:LogisticsStatusUpdate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    x=db.query(LogisticsModel).filter(LogisticsModel.id==logistics_id,LogisticsModel.organization_id==user.organization_id).first()
    if not x:raise HTTPException(404,"Logistics record not found")
    if payload.status not in {"planned","scheduled","in_transit","delivered","cancelled"}:raise HTTPException(400,"Invalid logistics status")
    x.status=payload.status;sale=db.query(SaleModel).filter(SaleModel.id==x.sale_id,SaleModel.organization_id==user.organization_id).first()
    if sale:
        sale.delivery_status="delivered" if payload.status=="delivered" else ("in_transit" if payload.status=="in_transit" else ("scheduled" if payload.status=="scheduled" else sale.delivery_status))
        if payload.status=="delivered":sale.status="completed"
    db.commit();db.refresh(x);return to_schema(x)
