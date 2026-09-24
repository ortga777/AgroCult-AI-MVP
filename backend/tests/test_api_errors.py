from fastapi.testclient import TestClient

from app.main import app


def test_unknown_parcel_returns_404_for_core_climate_endpoints():
    with TestClient(app) as client:
        for endpoint in (
            "/api/v1/parcels/AO-NOT-FOUND/weather",
            "/api/v1/parcels/AO-NOT-FOUND/analysis",
            "/api/v1/parcels/AO-NOT-FOUND/climate/history",
            "/api/v1/parcels/AO-NOT-FOUND/planting-window",
            "/api/v1/parcels/AO-NOT-FOUND/risks",
            "/api/v1/parcels/AO-NOT-FOUND/suitability",
        ):
            response = client.get(endpoint)
            assert response.status_code == 404
            assert response.json() == {"detail": "Parcel not found"}
