from datetime import datetime, timezone
from app.schemas import Risk

def _level(score: int) -> str:
    if score >= 2:
        return "high"
    if score == 1:
        return "moderate"
    return "low"

def analyze_risks(weather: dict) -> list[Risk]:
    hourly = weather.get("hourly", {})
    temps = [x for x in hourly.get("temperature_2m", []) if x is not None]
    rain = [x or 0 for x in hourly.get("precipitation", [])]
    wind = [x for x in hourly.get("wind_speed_10m", []) if x is not None]
    risks: list[Risk] = []

    dry_hours = sum(1 for x in rain if x < 0.2)
    if dry_hours >= 120:
        risks.append(Risk(
            type="dry_spell", level=_level(2),
            title="Possible dry spell",
            message="A large share of forecast hours has very low precipitation. Check soil moisture and irrigation availability.",
            evidence={"low_precipitation_hours": dry_hours, "forecast_hours": len(rain)},
        ))
    if temps and max(temps) >= 38:
        risks.append(Risk(
            type="heat", level="high",
            title="High temperature signal",
            message="Forecast temperatures reach a level that can increase crop water stress. Agronomic validation is recommended.",
            evidence={"max_temperature_c": max(temps)},
        ))
    if wind and max(wind) >= 45:
        risks.append(Risk(
            type="wind", level="moderate",
            title="Strong wind signal",
            message="Forecast wind speeds may increase operational and crop stress risks.",
            evidence={"max_wind_kmh": max(wind)},
        ))
    return risks

def generated_at() -> datetime:
    return datetime.now(timezone.utc)
