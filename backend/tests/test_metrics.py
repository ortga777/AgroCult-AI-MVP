from app.services.production_metrics import loss_rate_percent, productivity_kg_per_hectare
from app.services.water_metrics import water_balance_percent, water_status

def test_productivity():
    assert productivity_kg_per_hectare(2500, 5) == 500.0

def test_productivity_invalid_area():
    assert productivity_kg_per_hectare(2500, 0) is None

def test_loss_rate():
    assert loss_rate_percent(900, 100) == 10.0

def test_water_balance_and_status():
    assert water_balance_percent(800, 1000) == 80.0
    assert water_status(800, 1000) == "attention"
    assert water_status(1200, 1000) == "adequate"
    assert water_status(500, 1000) == "critical"
