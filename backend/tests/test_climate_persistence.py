from datetime import date
from types import SimpleNamespace

ORG_ID = "ORG-LEGACY"

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.climate import ClimateDailyModel
from app.models.parcel import ParcelModel


def _create_test_parcel(db, parcel_id):
    parcel = ParcelModel(
        organization_id=ORG_ID,
        id=parcel_id,
        name="Parcela climate test",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=1.0,
    )
    db.add(parcel)
    db.commit()
    return parcel


def _cleanup(db, parcel_id):
    db.query(ClimateDailyModel).filter(
        ClimateDailyModel.parcel_id == parcel_id
    ).delete()
    db.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
    db.commit()


def test_climate_daily_persists_in_postgresql(db_session):
    parcel_id = "TEST-CLIMATE-001"
    try:
        _create_test_parcel(db_session, parcel_id)

        row = ClimateDailyModel(
            parcel_id=parcel_id,
            day=date(2026, 9, 22),
            temperature_min_c=20.1,
            temperature_mean_c=24.3,
            temperature_max_c=29.7,
            precipitation_mm=2.5,
            et0_mm=4.1,
            source="test",
        )
        db_session.add(row)
        db_session.commit()

        db_session.expire_all()
        persisted = (
            db_session.query(ClimateDailyModel)
            .filter(
                ClimateDailyModel.parcel_id == parcel_id,
                ClimateDailyModel.day == date(2026, 9, 22),
            )
            .one()
        )

        assert persisted.precipitation_mm == 2.5
        assert persisted.et0_mm == 4.1
        assert persisted.source == "test"
    finally:
        _cleanup(db_session, parcel_id)


def test_climate_daily_rejects_duplicate_parcel_day(db_session):
    parcel_id = "TEST-CLIMATE-002"
    day = date(2026, 9, 22)
    try:
        _create_test_parcel(db_session, parcel_id)

        db_session.add(
            ClimateDailyModel(
                parcel_id=parcel_id,
                day=day,
                precipitation_mm=1.0,
                source="test",
            )
        )
        db_session.commit()

        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(
                    ClimateDailyModel(
                        parcel_id=parcel_id,
                        day=day,
                        precipitation_mm=9.0,
                        source="duplicate-test",
                    )
                )
                db_session.flush()
    finally:
        _cleanup(db_session, parcel_id)


def test_historical_climate_endpoint_updates_existing_day(db_session, monkeypatch):
    from app.api import analysis

    parcel_id = "TEST-CLIMATE-003"
    user = SimpleNamespace(organization_id=ORG_ID)
    payloads = [
        {
            "daily": {
                "time": ["2026-09-22"],
                "temperature_2m_min": [20.0],
                "temperature_2m_mean": [24.0],
                "temperature_2m_max": [29.0],
                "precipitation_sum": [2.5],
                "et0_fao_evapotranspiration": [4.1],
            }
        },
        {
            "daily": {
                "time": ["2026-09-22"],
                "temperature_2m_min": [21.0],
                "temperature_2m_mean": [25.0],
                "temperature_2m_max": [30.0],
                "precipitation_sum": [7.5],
                "et0_fao_evapotranspiration": [4.8],
            }
        },
    ]

    async def fake_fetch_history(latitude, longitude, days):
        return payloads.pop(0)

    monkeypatch.setattr(analysis, "fetch_history", fake_fetch_history)

    try:
        _create_test_parcel(db_session, parcel_id)

        first = __import__("asyncio").run(
            analysis.parcel_climate_history(parcel_id, 365, db_session, user)
        )
        second = __import__("asyncio").run(
            analysis.parcel_climate_history(parcel_id, 365, db_session, user)
        )

        assert first[0].precipitation_mm == 2.5
        assert second[0].precipitation_mm == 7.5

        rows = (
            db_session.query(ClimateDailyModel)
            .filter(
                ClimateDailyModel.parcel_id == parcel_id,
                ClimateDailyModel.day == date(2026, 9, 22),
            )
            .all()
        )
        assert len(rows) == 1
        assert rows[0].temperature_min_c == 21.0
        assert rows[0].temperature_max_c == 30.0
        assert rows[0].precipitation_mm == 7.5
        assert rows[0].et0_mm == 4.8
        assert rows[0].source == "Open-Meteo Historical Weather API"
    finally:
        _cleanup(db_session, parcel_id)
