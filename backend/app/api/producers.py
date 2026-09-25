from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.db import get_db
from app.models.organization import UserModel
from app.models.producer import ProducerModel
from app.schemas import Producer, ProducerCreate

router = APIRouter(prefix="/producers", tags=["producers"])

def to_schema(p: ProducerModel) -> Producer:
    return Producer(
        id=p.id, name=p.name, phone=p.phone, province=p.province,
        municipality=p.municipality, producer_type=p.producer_type,
    )

@router.get("", response_model=list[Producer])
def list_producers(db: Session = Depends(get_db), user: UserModel = Depends(get_current_user)):
    return [
        to_schema(p)
        for p in db.query(ProducerModel)
        .filter(ProducerModel.organization_id == user.organization_id)
        .order_by(ProducerModel.created_at)
        .all()
    ]

@router.post("", response_model=Producer, status_code=201)
def create_producer(payload: ProducerCreate, db: Session = Depends(get_db),
                    user: UserModel = Depends(get_current_user)):
    p = ProducerModel(
        id=f"PR-{uuid4().hex[:8].upper()}",
        organization_id=user.organization_id,
        **payload.model_dump(),
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return to_schema(p)

@router.get("/{producer_id}", response_model=Producer)
def get_producer(producer_id: str, db: Session = Depends(get_db),
                 user: UserModel = Depends(get_current_user)):
    p = (
        db.query(ProducerModel)
        .filter(
            ProducerModel.id == producer_id,
            ProducerModel.organization_id == user.organization_id,
        )
        .first()
    )
    if not p:
        raise HTTPException(404, "Producer not found")
    return to_schema(p)
