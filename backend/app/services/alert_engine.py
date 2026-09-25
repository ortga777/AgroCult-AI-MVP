from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.ai.climate_engine import analyze_risks
from app.services.alerts import create_alert


ALERT_VALIDITY = timedelta(hours=48)


def sync_climate_alerts(db: Session, parcel_id: str, weather: dict, organization_id: str) -> list:
    valid_until = datetime.now(timezone.utc) + ALERT_VALIDITY
    alerts = []
    for risk in analyze_risks(weather):
        alerts.append(create_alert(
            db=db,
            parcel_id=parcel_id,
            organization_id=organization_id,
            alert_type=risk.type,
            level=risk.level,
            title=risk.title,
            message=risk.message,
            evidence=risk.evidence,
            source="Open-Meteo + AgroCult Climate Engine",
            valid_until=valid_until,
        ))
    return alerts
