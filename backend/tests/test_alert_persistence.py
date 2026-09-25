from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.db import get_db
from app.main import app
from app.models.alert import AlertModel
from app.models.parcel import ParcelModel
from app.services.alerts import active_unread, create_alert

ORG_ID = "ORG-LEGACY"


def _create_test_parcel(db, parcel_id):
    parcel = ParcelModel(
        organization_id=ORG_ID,
        id=parcel_id,
        name="Parcela alert test",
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


def test_create_alert_persists_and_deduplicates(db_session):
    parcel_id = "TEST-ALERT-001"
    try:
        _create_test_parcel(db_session, parcel_id)
        first = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heavy_rain",
            level="high", title="Heavy rain signal", message="Monitor drainage.",
            evidence={"max_precipitation_mm": 25},
        )
        second = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heavy_rain",
            level="high", title="Heavy rain signal", message="Same condition.",
            evidence={"max_precipitation_mm": 30},
        )
        assert first.id == second.id
        assert db_session.query(AlertModel).filter(AlertModel.parcel_id == parcel_id).count() == 1
        assert second.status == "unread"
        assert second.fingerprint == first.fingerprint
    finally:
        _cleanup(db_session, parcel_id)


def test_active_unread_excludes_expired_alerts(db_session):
    parcel_id = "TEST-ALERT-002"
    try:
        _create_test_parcel(db_session, parcel_id)
        create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heat",
            level="moderate", title="Expired heat signal", message="Expired.",
            valid_until=datetime.now(timezone.utc) - timedelta(minutes=1),
        )
        active = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="wind",
            level="moderate", title="Active wind signal", message="Active.",
            valid_until=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        result = active_unread(db_session, parcel_id, ORG_ID)
        assert [alert.id for alert in result] == [active.id]
    finally:
        _cleanup(db_session, parcel_id)


def test_alert_api_lists_filters_and_marks_read(db_session):
    parcel_id = "TEST-ALERT-003"
    try:
        _create_test_parcel(db_session, parcel_id)
        alert = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heat",
            level="moderate", title="Elevated temperature signal",
            message="Monitor water availability.",
            evidence={"max_temperature_c": 35},
        )

        def override_get_db():
            yield db_session

        app.dependency_overrides[get_db] = override_get_db

        from types import SimpleNamespace
        from app.api import alerts as alerts_api
        app.dependency_overrides[alerts_api.get_current_user] = lambda: SimpleNamespace(organization_id=ORG_ID)

        with TestClient(app) as client:
            response = client.get("/api/v1/alerts", params={"parcel_id": parcel_id, "unread_only": "true"})
            assert response.status_code == 200
            payload = response.json()
            assert len(payload) == 1
            assert payload[0]["id"] == alert.id
            assert payload[0]["evidence"]["max_temperature_c"] == 35
            assert payload[0]["status"] == "unread"

            response = client.patch(f"/api/v1/alerts/{alert.id}/read", json={"status": "read"})
            assert response.status_code == 200
            assert response.json()["status"] == "read"

            response = client.get("/api/v1/alerts", params={"parcel_id": parcel_id, "unread_only": "true"})
            assert response.status_code == 200
            assert response.json() == []

            response = client.patch("/api/v1/alerts/AL-NOT-FOUND/read", json={"status": "read"})
            assert response.status_code == 404
            assert response.json() == {"detail": "Alert not found"}
    finally:
        app.dependency_overrides.pop(get_db, None)
        from app.api import alerts as alerts_api
        app.dependency_overrides.pop(alerts_api.get_current_user, None)
        _cleanup(db_session, parcel_id)


def test_create_alert_allows_same_condition_in_a_new_occurrence_window(db_session):
    parcel_id = "TEST-ALERT-004"
    try:
        _create_test_parcel(db_session, parcel_id)
        first = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heat",
            level="moderate", title="Elevated temperature signal",
            message="First occurrence.", occurrence_key="2026-09-24",
        )
        repeat = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heat",
            level="moderate", title="Elevated temperature signal",
            message="Same occurrence.", occurrence_key="2026-09-24",
        )
        next_window = create_alert(
            db=db_session, parcel_id=parcel_id, organization_id=ORG_ID, alert_type="heat",
            level="moderate", title="Elevated temperature signal",
            message="New occurrence.", occurrence_key="2026-09-25",
        )
        assert first.id == repeat.id
        assert next_window.id != first.id
        assert db_session.query(AlertModel).filter(AlertModel.parcel_id == parcel_id).count() == 2
    finally:
        _cleanup(db_session, parcel_id)
