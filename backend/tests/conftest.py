import pytest

from app.db import SessionLocal
from app.models.organization import OrganizationModel


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        organization = db.get(OrganizationModel, "ORG-LEGACY")
        if organization is None:
            db.add(
                OrganizationModel(
                    id="ORG-LEGACY",
                    name="AgroCult Test Organization",
                    slug="agrocult-test-organization",
                )
            )
            db.commit()
        yield db
    finally:
        db.rollback()
        db.close()
