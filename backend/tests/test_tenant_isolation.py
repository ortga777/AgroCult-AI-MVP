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


from app.api import impact, irrigation, logistics, market, sales
from app.models.irrigation import IrrigationModel
from app.models.market import BuyerModel, MarketDemandModel
from app.models.offer import OfferModel
from app.models.sale import SaleModel
from app.models.logistics import LogisticsModel
from app.models.impact import ImpactSnapshotModel

def test_operations_are_tenant_scoped(db_session):
    _ensure_org(db_session, ORG_B)
    parcel_id = "TENANT-B-PARCEL-003"
    _parcel(db_session, ORG_B, parcel_id)
    irrigation_id = "TENANT-B-IRR-001"
    buyer_id = "TENANT-B-BUYER-001"
    demand_id = "TENANT-B-DEMAND-001"
    production_id = "TENANT-B-CYCLE-003"
    offer_id = "TENANT-B-OFFER-001"
    sale_id = "TENANT-B-SALE-001"
    logistics_id = "TENANT-B-LOG-001"
    snapshot_id = "TENANT-B-IMPACT-001"
    db_session.add_all([
        IrrigationModel(id=irrigation_id, organization_id=ORG_B, parcel_id=parcel_id, area_served_hectares=1),
        BuyerModel(id=buyer_id, organization_id=ORG_B, name="Tenant B Buyer"),
        MarketDemandModel(id=demand_id, organization_id=ORG_B, buyer_id=buyer_id, crop="maize", quantity_kg=10),
        ProductionCycleModel(id=production_id, organization_id=ORG_B, parcel_id=parcel_id, crop="maize", area_cultivated_hectares=1, status="harvested", actual_quantity_kg=10),
        OfferModel(id=offer_id, organization_id=ORG_B, demand_id=demand_id, production_id=production_id, quantity_kg=5),
        SaleModel(id=sale_id, organization_id=ORG_B, offer_id=offer_id, quantity_kg=5, price_per_kg=1, total_value=5),
        LogisticsModel(id=logistics_id, organization_id=ORG_B, sale_id=sale_id, quantity_kg=5),
        ImpactSnapshotModel(id=snapshot_id, organization_id=ORG_B, period="all-time"),
    ])
    db_session.commit()
    try:
        user_a = SimpleNamespace(organization_id=ORG_A)
        assert irrigation.list_irrigation(db=db_session, user=user_a) == []
        assert market.list_buyers(db=db_session, user=user_a) == []
        assert market.list_demands(db=db_session, user=user_a) == []
        assert market.list_offers(db=db_session, user=user_a) == []
        assert sales.list_sales(db=db_session, user=user_a) == []
        assert logistics.list_logistics(db=db_session, user=user_a) == []
        assert impact.list_snapshots(db=db_session, user=user_a) == []
    finally:
        for model, ident in [
            (ImpactSnapshotModel, snapshot_id), (LogisticsModel, logistics_id), (SaleModel, sale_id),
            (OfferModel, offer_id), (ProductionCycleModel, production_id), (MarketDemandModel, demand_id), (BuyerModel, buyer_id),
            (IrrigationModel, irrigation_id),
        ]:
            db_session.query(model).filter(model.id == ident).delete()
        db_session.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
        db_session.commit()
