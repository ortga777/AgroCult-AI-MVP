from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.auth import get_current_user
from app.main import app

ORG_ID = "ORG-LEGACY"


def test_unknown_parcel_returns_404_for_core_climate_endpoints():
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(organization_id=ORG_ID)
    try:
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
    finally:
        app.dependency_overrides.pop(get_current_user, None)
