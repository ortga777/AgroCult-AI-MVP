from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api import analysis, production
from app.models.organization import OrganizationModel
from app.models.parcel import ParcelModel
from app.models.production import ProductionCycleModel

ORG_A = "ORG-LEGACY"
ORG_B = "ORG-TENANT-B"

def _ensure_org(db, organization_id):
    if db.get(OrganizationModel, organization_id) is None:
        db.add(OrganizationModel(
            id=organization_id,
            name="Tenant B",
            slug="tenant-b",
        ))
        db.commit()

def _parcel(db, organization_id, parcel_id):
    item = ParcelModel(
        id=parcel_id,
        organization_id=organization_id,
        name=f"Parcel {organization_id}",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=5,
        crop="maize",
    )
    db.add(item)
    db.commit()
    return item

def test_analysis_rejects_cross_tenant_parcel(db_session):
    parcel_id = "TENANT-B-PARCEL-001"
    _ensure_org(db_session, ORG_B)
    _parcel(db_session, ORG_B, parcel_id)
    try:
        with pytest.raises(HTTPException) as exc:
            analysis.get_parcel(parcel_id, ORG_A, db_session)
        assert exc.value.status_code == 404
    finally:
        db_session.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
        db_session.commit()

def test_production_rejects_cross_tenant_cycle(db_session):
    parcel_id = "TENANT-B-PARCEL-002"
    production_id = "TENANT-B-CYCLE-001"
    _ensure_org(db_session, ORG_B)
    _parcel(db_session, ORG_B, parcel_id)
    cycle = ProductionCycleModel(
        id=production_id,
        organization_id=ORG_B,
        parcel_id=parcel_id,
        crop="maize",
        area_cultivated_hectares=2,
        status="planned",
    )
    db_session.add(cycle)
    db_session.commit()
    try:
        with pytest.raises(HTTPException) as exc:
            production.get_production(production_id, ORG_A, db_session)
        assert exc.value.status_code == 404

        rows = production.list_production(
            db=db_session, user=SimpleNamespace(organization_id=ORG_A)
        )
        assert all(item.id != production_id for item in rows)
    finally:
        db_session.query(ProductionCycleModel).filter(
            ProductionCycleModel.id == production_id
        ).delete()
        db_session.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
        db_session.commit()
