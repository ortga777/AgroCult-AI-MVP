import asyncio

from app.models.parcel import ParcelModel

ORG_ID = "ORG-LEGACY"


def test_run_alert_refresh_cycle_continues_after_parcel_failure(db_session, monkeypatch):
    from app.services import alert_scheduler

    first = ParcelModel(
        organization_id=ORG_ID,
        id="SCHED-001",
        name="Scheduler failure",
        latitude=-8.8,
        longitude=13.2,
        area_hectares=1.0,
    )
    second = ParcelModel(
        organization_id=ORG_ID,
        id="SCHED-002",
        name="Scheduler success",
        latitude=-8.9,
        longitude=13.3,
        area_hectares=1.0,
    )
    first_latitude = first.latitude
    first_longitude = first.longitude
    second_latitude = second.latitude
    second_longitude = second.longitude

    db_session.add_all([first, second])
    db_session.commit()

    calls = []

    async def fake_forecast(latitude, longitude):
        if latitude == first_latitude:
            raise RuntimeError("weather service unavailable")
        calls.append((latitude, longitude))
        return {"hourly": {}}

    monkeypatch.setattr(alert_scheduler, "forecast", fake_forecast)
    monkeypatch.setattr(alert_scheduler, "SessionLocal", lambda: db_session)

    first_id = "SCHED-001"
    second_id = "SCHED-002"

    try:
        refreshed = asyncio.run(alert_scheduler.run_alert_refresh_cycle())
        assert refreshed == 1
        assert calls == [(second_latitude, second_longitude)]
    finally:
        db_session.query(ParcelModel).filter(
            ParcelModel.id.in_([first_id, second_id])
        ).delete(synchronize_session=False)
        db_session.commit()


def test_alert_scheduler_runs_cycle_before_sleep(monkeypatch):
    from app.services import alert_scheduler

    calls = []

    async def fake_cycle():
        calls.append("cycle")

    async def fake_sleep(seconds):
        calls.append(seconds)
        raise asyncio.CancelledError

    monkeypatch.setattr(alert_scheduler, "run_alert_refresh_cycle", fake_cycle)
    monkeypatch.setattr(alert_scheduler.asyncio, "sleep", fake_sleep)

    try:
        asyncio.run(alert_scheduler.alert_scheduler(900))
    except asyncio.CancelledError:
        pass

    assert calls == ["cycle", 900]
