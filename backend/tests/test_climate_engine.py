from app.ai.climate_engine import analyze_risks

def test_heat_risk():
    data = {"hourly": {"temperature_2m": [39, 40], "precipitation": [0, 0], "wind_speed_10m": [10, 12]}}
    risks = analyze_risks(data)
    assert any(r.type == "heat" and r.level == "high" for r in risks)

def test_no_risk_for_mild_weather():
    data = {"hourly": {"temperature_2m": [24, 25], "precipitation": [3, 2], "wind_speed_10m": [10, 12]}}
    assert analyze_risks(data) == []
