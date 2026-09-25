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
from app.models.organization import UserModel
from app.schemas import ImpactSummary, ImpactSnapshot
from app.services.auth import get_current_user

router=APIRouter(prefix="/impact",tags=["impact"])

def calculate(db:Session,organization_id:str)->dict:
    parcels=db.query(ParcelModel).filter(ParcelModel.organization_id==organization_id,ParcelModel.area_hectares>0).all()
    productions=db.query(ProductionCycleModel).filter(ProductionCycleModel.organization_id==organization_id).all()
    completed=db.query(SaleModel).filter(SaleModel.organization_id==organization_id,SaleModel.status=="completed").all()
    logistics=db.query(LogisticsModel).filter(LogisticsModel.organization_id==organization_id).all()
    return {"period":"all-time","hectares_activated":round(sum(p.area_hectares for p in parcels),2),"producers":db.query(func.count(ProducerModel.id)).filter(ProducerModel.organization_id==organization_id).scalar() or 0,
      "youth_producers":0,"women_producers":0,"production_kg":round(sum((p.actual_quantity_kg or 0) for p in productions),2),
      "commercialized_kg":round(sum(s.quantity_kg for s in completed),2),"sales_value":round(sum(s.total_value for s in completed),2),
      "logistics_loss_kg":round(sum(x.loss_quantity_kg or 0 for x in logistics),2),"buyers":db.query(func.count(BuyerModel.id)).filter(BuyerModel.organization_id==organization_id).scalar() or 0,"completed_sales":len(completed)}

@router.get("/summary",response_model=ImpactSummary)
def impact_summary(db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    return ImpactSummary(**calculate(db,user.organization_id),calculated_at=datetime.now(timezone.utc))

@router.post("/snapshots",response_model=ImpactSnapshot,status_code=201)
def create_snapshot(db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    data=calculate(db,user.organization_id);x=ImpactSnapshotModel(id=f"IM-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,**data)
    db.add(x);db.commit();db.refresh(x);return ImpactSnapshot(**data,calculated_at=x.created_at,id=x.id,created_at=x.created_at)

@router.get("/snapshots",response_model=list[ImpactSnapshot])
def list_snapshots(db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    items=db.query(ImpactSnapshotModel).filter(ImpactSnapshotModel.organization_id==user.organization_id).order_by(ImpactSnapshotModel.created_at.desc()).all()
    return [ImpactSnapshot(id=x.id,period=x.period,hectares_activated=x.hectares_activated,producers=x.producers,youth_producers=x.youth_producers,women_producers=x.women_producers,production_kg=x.production_kg,commercialized_kg=x.commercialized_kg,sales_value=x.sales_value,logistics_loss_kg=x.logistics_loss_kg,buyers=x.buyers,completed_sales=x.completed_sales,calculated_at=x.created_at,created_at=x.created_at) for x in items]
