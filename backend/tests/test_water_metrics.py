from app.services.water_metrics import water_balance_percent, water_status

def test_water_balance():
    assert water_balance_percent(800, 1000) == 80

def test_water_status():
    assert water_status(500, 1000) == "critical"
    assert water_status(800, 1000) == "attention"
    assert water_status(1000, 1000) == "adequate"
