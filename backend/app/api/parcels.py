from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.parcel import ParcelModel
from app.models.producer import ProducerModel
from app.schemas import Parcel, ParcelCreate
from app.api.auth import get_current_user
from app.models.organization import UserModel

router = APIRouter(prefix="/parcels", tags=["parcels"])

def to_schema(p: ParcelModel) -> Parcel:
    return Parcel(
        id=p.id,
        name=p.name,
        latitude=p.latitude,
        longitude=p.longitude,
        area_hectares=p.area_hectares,
        crop=p.crop,
        soil_type=p.soil_type,
        water_source=p.water_source,
        producer_id=p.producer_id,
    )

@router.get("", response_model=list[Parcel])
def list_parcels(db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    return [to_schema(p) for p in db.query(ParcelModel).filter(ParcelModel.organization_id == user.organization_id).order_by(ParcelModel.created_at).all()]

@router.post("", response_model=Parcel, status_code=201)
def create_parcel(payload: ParcelCreate, db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    data = payload.model_dump()
    producer_id = data.get("producer_id")
    if producer_id and not db.get(ProducerModel, producer_id):
        raise HTTPException(400, "Producer not found")
    p = ParcelModel(id=f"AO-{uuid4().hex[:8].upper()}", organization_id=user.organization_id, **data)
    db.add(p)
    db.commit()
    db.refresh(p)
    return to_schema(p)

@router.get("/{parcel_id}", response_model=Parcel)
def get_parcel(parcel_id: str, db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    p = db.query(ParcelModel).filter(ParcelModel.id == parcel_id, ParcelModel.organization_id == user.organization_id).first()
    if not p:
        raise HTTPException(404, "Parcel not found")
    return to_schema(p)
