import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.alert import AlertModel

def fingerprint(parcel_id: str, alert_type: str, level: str, title: str) -> str:
    raw = "|".join([parcel_id, alert_type, level, title])
    return hashlib.sha256(raw.encode()).hexdigest()[:64]

def create_alert(
    db: Session,
    parcel_id: str,
    alert_type: str,
    level: str,
    title: str,
    message: str,
    evidence: dict | None = None,
    source: str = "agrocult-ai",
    valid_until: datetime | None = None,
) -> AlertModel:
    fp = fingerprint(parcel_id, alert_type, level, title)
    existing = db.query(AlertModel).filter(AlertModel.fingerprint == fp).first()
    if existing:
        return existing
    alert = AlertModel(
        id=f"AL-{hashlib.sha1(fp.encode()).hexdigest()[:8].upper()}",
        parcel_id=parcel_id,
        alert_type=alert_type,
        level=level,
        title=title,
        message=message,
        source=source,
        evidence_json=json.dumps(evidence or {}, ensure_ascii=False),
        fingerprint=fp,
        status="unread",
        valid_until=valid_until,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert

def active_unread(db: Session, parcel_id: str | None = None) -> list[AlertModel]:
    query = db.query(AlertModel).filter(AlertModel.status == "unread")
    now = datetime.now(timezone.utc)
    query = query.filter((AlertModel.valid_until.is_(None)) | (AlertModel.valid_until >= now))
    if parcel_id:
        query = query.filter(AlertModel.parcel_id == parcel_id)
    return query.order_by(AlertModel.created_at.desc()).all()
