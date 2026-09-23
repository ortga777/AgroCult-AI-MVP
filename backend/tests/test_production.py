from app.services.production_metrics import loss_rate_percent, productivity_kg_per_hectare
from app.schemas import ProductionCycleCreate

def test_production_schema():
    cycle = ProductionCycleCreate(
        parcel_id="AO-TEST",
        crop="maize",
        campaign="2026",
        area_cultivated_hectares=5,
        expected_quantity_kg=10000,
    )
    assert cycle.crop == "maize"
    assert cycle.area_cultivated_hectares == 5

def test_productivity():
    assert productivity_kg_per_hectare(10000, 5) == 2000

def test_loss_rate():
    assert loss_rate_percent(900, 100) == 10
