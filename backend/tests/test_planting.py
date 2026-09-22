from app.ai.planting import estimate_planting_windows

def test_planting_window_returns_crop():
    points = [
        {"day": "2026-01-01", "temperature_mean_c": 25, "precipitation_mm": 8},
        {"day": "2026-01-02", "temperature_mean_c": 26, "precipitation_mm": 10},
        {"day": "2026-01-03", "temperature_mean_c": 27, "precipitation_mm": 12},
    ]
    result = estimate_planting_windows(points, "maize")
    assert result[0]["crop"] == "maize"
    assert result[0]["score"] > 0
