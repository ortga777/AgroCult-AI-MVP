from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.producer import ProducerModel
from app.schemas import Producer, ProducerCreate

router = APIRouter(prefix="/producers", tags=["producers"])

def to_schema(p: ProducerModel) -> Producer:
    return Producer(
        id=p.id,
        name=p.name,
        phone=p.phone,
        province=p.province,
        municipality=p.municipality,
        producer_type=p.producer_type,
    )

@router.get("", response_model=list[Producer])
def list_producers(db: Session = Depends(get_db)):
    return [to_schema(p) for p in db.query(ProducerModel).order_by(ProducerModel.created_at).all()]

@router.post("", response_model=Producer, status_code=201)
def create_producer(payload: ProducerCreate, db: Session = Depends(get_db)):
    p = ProducerModel(id=f"PR-{uuid4().hex[:8].upper()}", **payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return to_schema(p)

@router.get("/{producer_id}", response_model=Producer)
def get_producer(producer_id: str, db: Session = Depends(get_db)):
    p = db.get(ProducerModel, producer_id)
    if not p:
        raise HTTPException(404, "Producer not found")
    return to_schema(p)
