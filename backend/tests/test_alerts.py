import asyncio

from app.models.alert import AlertModel
from app.models.parcel import ParcelModel
from app.services.alerts import fingerprint


def test_alert_fingerprint_is_stable():
    a = fingerprint("AO-1", "rain", "high", "Heavy rain")
    b = fingerprint("AO-1", "rain", "high", "Heavy rain")
    assert a == b


def test_refresh_alerts_endpoint_generates_persistent_alert(db_session, monkeypatch):
    from app.api import alerts

    parcel_id = "TEST-ALERT-001"
    parcel = ParcelModel(
        id=parcel_id,
        name="Parcela alert test",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=1.0,
    )
    db_session.add(parcel)
    db_session.commit()

    async def fake_forecast(latitude, longitude):
        return {
            "hourly": {
                "precipitation": [0.0] * 120,
                "temperature_2m": [30.0] * 120,
                "wind_speed_10m": [10.0] * 120,
                "relative_humidity_2m": [60.0] * 120,
                "et0_fao_evapotranspiration": [1.0] * 120,
            }
        }

    monkeypatch.setattr(alerts, "forecast", fake_forecast)

    try:
        result = asyncio.run(alerts.refresh_alerts(parcel_id, db_session))
        assert len(result) == 1
        assert result[0].alert_type == "dry_spell"
        assert result[0].status == "unread"
        assert result[0].valid_until is not None

        persisted = (
            db_session.query(AlertModel)
            .filter(AlertModel.parcel_id == parcel_id)
            .all()
        )
        assert len(persisted) == 1
    finally:
        db_session.query(AlertModel).filter(AlertModel.parcel_id == parcel_id).delete()
        db_session.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
        db_session.commit()


def test_refresh_alerts_deduplicates_and_preserves_read_state(db_session, monkeypatch):
    from app.api import alerts

    parcel_id = "TEST-ALERT-002"
    parcel = ParcelModel(
        id=parcel_id,
        name="Parcela alert lifecycle",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=1.0,
    )
    db_session.add(parcel)
    db_session.commit()

    async def fake_forecast(latitude, longitude):
        return {
            "hourly": {
                "precipitation": [0.0] * 120,
                "temperature_2m": [30.0] * 120,
                "wind_speed_10m": [10.0] * 120,
                "relative_humidity_2m": [60.0] * 120,
                "et0_fao_evapotranspiration": [1.0] * 120,
            }
        }

    monkeypatch.setattr(alerts, "forecast", fake_forecast)

    try:
        first = asyncio.run(alerts.refresh_alerts(parcel_id, db_session))
        assert len(first) == 1

        first_expiry = first[0].valid_until
        assert first_expiry is not None

        second = asyncio.run(alerts.refresh_alerts(parcel_id, db_session))
        assert len(second) == 1
        assert second[0].id == first[0].id
        assert second[0].valid_until == first_expiry

        alert = db_session.get(AlertModel, first[0].id)
        assert alert is not None
        alert.status = "read"
        db_session.commit()

        third = asyncio.run(alerts.refresh_alerts(parcel_id, db_session))
        assert len(third) == 1
        assert third[0].id == first[0].id
        assert third[0].status == "read"

        persisted = (
            db_session.query(AlertModel)
            .filter(AlertModel.parcel_id == parcel_id)
            .all()
        )
        assert len(persisted) == 1
    finally:
        db_session.query(AlertModel).filter(AlertModel.parcel_id == parcel_id).delete()
        db_session.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
        db_session.commit()


def test_refresh_alerts_endpoint_rejects_unknown_parcel(db_session):
    from app.api import alerts
    from fastapi import HTTPException

    try:
        asyncio.run(alerts.refresh_alerts("DOES-NOT-EXIST", db_session))
        assert False, "expected 404"
    except HTTPException as exc:
        assert exc.status_code == 404
