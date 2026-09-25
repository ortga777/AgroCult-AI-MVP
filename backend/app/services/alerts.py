import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.alert import AlertModel


def fingerprint(
    parcel_id: str,
    organization_id: str,
    alert_type: str,
    level: str,
    title: str,
    occurrence_key: str | None = None,
) -> str:
    key = occurrence_key or datetime.now(timezone.utc).date().isoformat()
    raw = "|".join([organization_id, parcel_id, alert_type, level, title, key])
    return hashlib.sha256(raw.encode()).hexdigest()[:64]


def create_alert(
    db: Session,
    parcel_id: str,
    organization_id: str,
    alert_type: str,
    level: str,
    title: str,
    message: str,
    evidence: dict | None = None,
    source: str = "agrocult-ai",
    valid_until: datetime | None = None,
    occurrence_key: str | None = None,
) -> AlertModel:
    fp = fingerprint(parcel_id, organization_id, alert_type, level, title, occurrence_key)
    existing = db.query(AlertModel).filter(AlertModel.fingerprint == fp).first()
    if existing:
        if evidence is not None:
            existing.evidence_json = json.dumps(evidence, ensure_ascii=False)
        existing.message = message
        existing.source = source
        # Keep the original expiry for an existing occurrence. Background refreshes
        # must not extend the same alert indefinitely.
        db.commit()
        db.refresh(existing)
        return existing

    alert = AlertModel(
        id=f"AL-{hashlib.sha1(fp.encode()).hexdigest()[:8].upper()}",
        parcel_id=parcel_id,
        organization_id=organization_id,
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
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.query(AlertModel).filter(AlertModel.fingerprint == fp).first()
        if existing:
            return existing
        raise
    db.refresh(alert)
    return alert


def active_unread(db: Session, parcel_id: str | None = None, organization_id: str | None = None) -> list[AlertModel]:
    query = db.query(AlertModel).filter(AlertModel.status == "unread")
    now = datetime.now(timezone.utc)
    query = query.filter((AlertModel.valid_until.is_(None)) | (AlertModel.valid_until >= now))
    if organization_id:
        query = query.filter(AlertModel.organization_id == organization_id)
    if parcel_id:
        query = query.filter(AlertModel.parcel_id == parcel_id)
    return query.order_by(AlertModel.created_at.desc()).all()
