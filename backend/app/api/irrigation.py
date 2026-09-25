from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.irrigation import IrrigationModel
from app.models.parcel import ParcelModel
from app.models.organization import UserModel
from app.schemas import Irrigation, IrrigationCreate
from app.services.auth import get_current_user
from app.services.water_metrics import water_balance_percent, water_status

router = APIRouter(prefix="/irrigation", tags=["water-irrigation"])

def to_schema(item):
    return Irrigation(id=item.id, parcel_id=item.parcel_id, water_source=item.water_source, system_type=item.system_type,
        available_liters_day=item.available_liters_day, required_liters_day=item.required_liters_day, storage_liters=item.storage_liters,
        area_served_hectares=item.area_served_hectares, active=item.active, notes=item.notes,
        water_balance_percent=water_balance_percent(item.available_liters_day, item.required_liters_day),
        status=water_status(item.available_liters_day, item.required_liters_day), created_at=item.created_at, updated_at=item.updated_at)

@router.get("", response_model=list[Irrigation])
def list_irrigation(parcel_id: str | None = None, db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    q=db.query(IrrigationModel).filter(IrrigationModel.organization_id==user.organization_id)
    if parcel_id: q=q.filter(IrrigationModel.parcel_id==parcel_id)
    return [to_schema(x) for x in q.order_by(IrrigationModel.created_at.desc()).all()]

@router.post("", response_model=Irrigation, status_code=201)
def create_irrigation(payload: IrrigationCreate, db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    parcel=db.query(ParcelModel).filter(ParcelModel.id==payload.parcel_id, ParcelModel.organization_id==user.organization_id).first()
    if not parcel: raise HTTPException(404,"Parcel not found")
    if payload.area_served_hectares > parcel.area_hectares: raise HTTPException(400,"Irrigated area cannot exceed parcel area")
    item=IrrigationModel(id=f"IR-{uuid4().hex[:8].upper()}", organization_id=user.organization_id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item); return to_schema(item)

@router.get("/{irrigation_id}", response_model=Irrigation)
def get_irrigation(irrigation_id: str, db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    item=db.query(IrrigationModel).filter(IrrigationModel.id==irrigation_id, IrrigationModel.organization_id==user.organization_id).first()
    if not item: raise HTTPException(404,"Irrigation record not found")
    return to_schema(item)
