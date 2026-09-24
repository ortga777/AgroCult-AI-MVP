from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.ai.climate_engine import analyze_risks
from app.services.alerts import create_alert

def sync_climate_alerts(db: Session, parcel_id: str, weather: dict) -> list:
    created = []
    for risk in analyze_risks(weather):
        created.append(create_alert(
            db=db,
            parcel_id=parcel_id,
            alert_type=risk.type,
            level=risk.level,
            title=risk.title,
            message=risk.message,
            evidence=risk.evidence,
            source="Open-Meteo + AgroCult Climate Engine",
        ))
    return created
