from uuid import uuid4
from fastapi import APIRouter, HTTPException
from app.schemas import Parcel, ParcelCreate

router = APIRouter(prefix="/parcels", tags=["parcels"])
_store: dict[str, Parcel] = {}

@router.get("", response_model=list[Parcel])
def list_parcels():
    return list(_store.values())

@router.post("", response_model=Parcel, status_code=201)
def create_parcel(payload: ParcelCreate):
    parcel = Parcel(id=f"AO-{uuid4().hex[:8].upper()}", **payload.model_dump())
    _store[parcel.id] = parcel
    return parcel

@router.get("/{parcel_id}", response_model=Parcel)
def get_parcel(parcel_id: str):
    parcel = _store.get(parcel_id)
    if not parcel:
        raise HTTPException(404, "Parcel not found")
    return parcel

def get_store():
    return _store
