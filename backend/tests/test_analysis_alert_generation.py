from fastapi.testclient import TestClient

from app.db import get_db
from app.main import app
from app.models.alert import AlertModel
from app.models.parcel import ParcelModel


def _create_test_parcel(db, parcel_id):
    parcel = ParcelModel(
        id=parcel_id,
        name="Parcela climate alert test",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=2.0,
        crop="maize",
    )
    db.add(parcel)
    db.commit()
    return parcel


def _cleanup(db, parcel_id):
    db.query(AlertModel).filter(AlertModel.parcel_id == parcel_id).delete()
    db.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
    db.commit()


def test_analysis_generates_and_persists_climate_alerts(db_session, monkeypatch):
    parcel_id = "TEST-ANALYSIS-ALERT-001"
    weather = {
        "hourly": {
            "temperature_2m": [39.0],
            "precipitation": [0.0],
            "wind_speed_10m": [65.0],
            "relative_humidity_2m": [40.0],
            "et0_fao_evapotranspiration": [1.5],
        }
    }

    async def fake_forecast(latitude, longitude):
        return weather

    try:
        _create_test_parcel(db_session, parcel_id)
        monkeypatch.setattr("app.api.analysis.forecast", fake_forecast)

        def override_get_db():
            yield db_session

        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as client:
            response = client.get(f"/api/v1/parcels/{parcel_id}/analysis")
            assert response.status_code == 200

            risks = response.json()["risks"]
            assert {risk["type"] for risk in risks} == {"heat", "wind"}

            alerts = db_session.query(AlertModel).filter(
                AlertModel.parcel_id == parcel_id
            ).all()
            assert {alert.alert_type for alert in alerts} == {"heat", "wind"}
            assert all(alert.status == "unread" for alert in alerts)\n            assert all(alert.valid_until is not None for alert in alerts)

            response = client.get(
                "/api/v1/alerts",
                params={"parcel_id": parcel_id, "unread_only": "true"},
            )
            assert response.status_code == 200
            assert {item["alert_type"] for item in response.json()} == {"heat", "wind"}

            response = client.get(f"/api/v1/parcels/{parcel_id}/analysis")
            assert response.status_code == 200
            assert db_session.query(AlertModel).filter(
                AlertModel.parcel_id == parcel_id
            ).count() == 2
    finally:
        app.dependency_overrides.pop(get_db, None)
        _cleanup(db_session, parcel_id)
