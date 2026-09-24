from app.ai.climate_engine import analyze_risks

def test_detects_heat_and_wind():
    weather = {
        "hourly": {
            "temperature_2m": [30, 39],
            "precipitation": [0, 0],
            "wind_speed_10m": [20, 65],
            "relative_humidity_2m": [50, 55],
            "et0_fao_evapotranspiration": [2, 2],
        }
    }
    risks = analyze_risks(weather)
    types = {risk.type for risk in risks}
    assert "heat" in types
    assert "wind" in types

def test_detects_intense_rain():
    weather = {
        "hourly": {
            "temperature_2m": [28],
            "precipitation": [22],
            "wind_speed_10m": [10],
            "relative_humidity_2m": [80],
            "et0_fao_evapotranspiration": [1],
        }
    }
    risks = analyze_risks(weather)
    assert any(risk.type == "heavy_rain" for risk in risks)

def test_detects_water_pressure():
    weather = {
        "hourly": {
            "temperature_2m": [30, 30],
            "precipitation": [0, 0],
            "wind_speed_10m": [10, 10],
            "relative_humidity_2m": [60, 60],
            "et0_fao_evapotranspiration": [5, 5],
        }
    }
    risks = analyze_risks(weather)
    assert any(risk.type == "water_stress" for risk in risks)

def test_empty_weather_has_no_risks():
    assert analyze_risks({}) == []
