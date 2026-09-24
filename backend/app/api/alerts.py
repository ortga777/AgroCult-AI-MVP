import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.alert import AlertModel
from app.schemas import Alert, AlertStatusUpdate
from app.services.alerts import active_unread

router = APIRouter(prefix="/alerts", tags=["alerts"])

def to_schema(a: AlertModel) -> Alert:
    return Alert(
        id=a.id,
        parcel_id=a.parcel_id,
        alert_type=a.alert_type,
        level=a.level,
        title=a.title,
        message=a.message,
        source=a.source,
        evidence=json.loads(a.evidence_json or "{}"),
        status=a.status,
        created_at=a.created_at,
        valid_until=a.valid_until,
    )

@router.get("", response_model=list[Alert])
def list_alerts(parcel_id: str | None = None, unread_only: bool = False, db: Session = Depends(get_db)):
    if unread_only:
        return [to_schema(a) for a in active_unread(db, parcel_id)]
    query = db.query(AlertModel)
    if parcel_id:
        query = query.filter(AlertModel.parcel_id == parcel_id)
    return [to_schema(a) for a in query.order_by(AlertModel.created_at.desc()).all()]

@router.patch("/{alert_id}/read", response_model=Alert)
def mark_read(alert_id: str, payload: AlertStatusUpdate, db: Session = Depends(get_db)):
    alert = db.get(AlertModel, alert_id)
    if not alert:
        raise HTTPException(404, "Alert not found")
    if payload.status not in {"read", "unread"}:
        raise HTTPException(400, "Invalid alert status")
    alert.status = payload.status
    db.commit()
    db.refresh(alert)
    return to_schema(alert)
