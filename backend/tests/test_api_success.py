import asyncio
from datetime import date

ORG_ID = "ORG-LEGACY"

from app.api import analysis
from app.models.climate import ClimateDailyModel
from app.models.parcel import ParcelModel


def _create_test_parcel(db, parcel_id):
    parcel = ParcelModel(
        organization_id=ORG_ID,
        id=parcel_id,
        name="Parcela API success test",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=2.0,
        crop="maize",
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


def _forecast_payload():
    return {
        "timezone": "Africa/Luanda",
        "hourly": {
            "time": [
                "2026-09-24T08:00",
                "2026-09-24T09:00",
            ],
            "temperature_2m": [24.0, 25.0],
            "precipitation": [0.0, 0.5],
            "wind_speed_10m": [12.0, 15.0],
            "relative_humidity_2m": [70.0, 75.0],
            "et0_fao_evapotranspiration": [0.4, 0.5],
        },
    }


def test_weather_endpoint_returns_forecast_points(db_session, monkeypatch):
    parcel_id = "TEST-API-SUCCESS-001"

    async def fake_forecast(latitude, longitude):
        return _forecast_payload()

    monkeypatch.setattr(analysis, "forecast", fake_forecast)

    try:
        _create_test_parcel(db_session, parcel_id)

        result = asyncio.run(
            analysis.parcel_weather(parcel_id, db_session)
        )

        assert result["source"] == "Open-Meteo"
        assert result["timezone"] == "Africa/Luanda"
        assert len(result["points"]) == 2
        assert result["points"][0]["temperature_c"] == 24.0
        assert result["points"][1]["precipitation_mm"] == 0.5
    finally:
        _cleanup(db_session, parcel_id)


def test_analysis_endpoint_returns_risks_and_suitability(db_session, monkeypatch):
    parcel_id = "TEST-API-SUCCESS-002"

    async def fake_forecast(latitude, longitude):
        return _forecast_payload()

    monkeypatch.setattr(analysis, "forecast", fake_forecast)
    monkeypatch.setattr(
        analysis,
        "sync_climate_alerts",
        lambda db, parcel_id, data, organization_id: None,
    )

    try:
        _create_test_parcel(db_session, parcel_id)

        result = asyncio.run(
            analysis.parcel_analysis(parcel_id, db_session)
        )

        assert result.parcel_id == parcel_id
        assert result.source.startswith("Open-Meteo")
        assert result.risks == []
        assert len(result.suitability) == 4
        assert {item.crop for item in result.suitability} == {
            "maize", "beans", "tomato", "potato"
        }
    finally:
        _cleanup(db_session, parcel_id)


def test_planting_window_endpoint_persists_and_returns_crop_window(
    db_session, monkeypatch
):
    parcel_id = "TEST-API-SUCCESS-003"
    history_payload = {
        "daily": {
            "time": ["2026-09-20", "2026-09-21"],
            "temperature_2m_min": [20.0, 21.0],
            "temperature_2m_mean": [24.0, 25.0],
            "temperature_2m_max": [29.0, 30.0],
            "precipitation_sum": [5.0, 6.0],
            "et0_fao_evapotranspiration": [4.0, 4.2],
        }
    }

    async def fake_fetch_history(latitude, longitude, days):
        return history_payload

    monkeypatch.setattr(analysis, "fetch_history", fake_fetch_history)

    try:
        _create_test_parcel(db_session, parcel_id)

        result = asyncio.run(
            analysis.parcel_planting_window(
                parcel_id, "maize", 365, db_session
            )
        )

        assert len(result) == 1
        assert result[0]["crop"] == "maize"
        assert result[0]["score"] == 100
        assert result[0]["window_start"] == date(2026, 9, 20)
        assert result[0]["window_end"] == date(2026, 9, 21)
        assert (
            db_session.query(ClimateDailyModel)
            .filter(ClimateDailyModel.parcel_id == parcel_id)
            .count()
            == 2
        )
    finally:
        _cleanup(db_session, parcel_id)
