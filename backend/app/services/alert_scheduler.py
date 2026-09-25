import asyncio
import logging

from app.db import SessionLocal
from app.models.parcel import ParcelModel
from app.services.alert_engine import sync_climate_alerts
from app.services.open_meteo import forecast

logger = logging.getLogger(__name__)


async def run_alert_refresh_cycle() -> int:
    db = SessionLocal()
    try:
        parcels = db.query(
            ParcelModel.id,
            ParcelModel.latitude,
            ParcelModel.longitude,
            ParcelModel.organization_id,
        ).all()
    finally:
        db.close()

    refreshed = 0
    for parcel_id, latitude, longitude, organization_id in parcels:
        try:
            weather = await forecast(latitude, longitude)
            db = SessionLocal()
            try:
                sync_climate_alerts(db, parcel_id, weather, organization_id)
                refreshed += 1
            finally:
                db.close()
        except Exception:
            logger.exception("Automatic alert refresh failed for parcel %s", parcel_id)

    return refreshed


async def alert_scheduler(interval_seconds: int) -> None:
    while True:
        try:
            await run_alert_refresh_cycle()
        except Exception:
            logger.exception("Automatic alert refresh cycle failed")
        await asyncio.sleep(interval_seconds)
