from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.parcel import ParcelModel
from app.schemas import Parcel, ParcelCreate

router = APIRouter(prefix="/parcels", tags=["parcels"])

def to_schema(p: ParcelModel) -> Parcel:
    return Parcel(id=p.id, name=p.name, latitude=p.latitude, longitude=p.longitude, area_hectares=p.area_hectares, crop=p.crop)

@router.get("", response_model=list[Parcel])
def list_parcels(db: Session = Depends(get_db)):
    return [to_schema(p) for p in db.query(ParcelModel).order_by(ParcelModel.created_at).all()]

@router.post("", response_model=Parcel, status_code=201)
def create_parcel(payload: ParcelCreate, db: Session = Depends(get_db)):
    p = ParcelModel(id=f"AO-{uuid4().hex[:8].upper()}", **payload.model_dump())
    db.add(p); db.commit(); db.refresh(p)
    return to_schema(p)

@router.get("/{parcel_id}", response_model=Parcel)
def get_parcel(parcel_id: str, db: Session = Depends(get_db)):
    p = db.get(ParcelModel, parcel_id)
    if not p: raise HTTPException(404, "Parcel not found")
    return to_schema(p)
