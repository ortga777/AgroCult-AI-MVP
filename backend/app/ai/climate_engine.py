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
    humidity = [x for x in hourly.get("relative_humidity_2m", []) if x is not None]
    et0 = [x for x in hourly.get("et0_fao_evapotranspiration", []) if x is not None]
    risks: list[Risk] = []

    if rain:
        dry_hours = sum(1 for x in rain if x < 0.2)
        if dry_hours >= 120:
            risks.append(Risk(
                type="dry_spell", level="high",
                title="Possible dry spell",
                message="A large share of forecast hours has very low precipitation. Check soil moisture and irrigation availability.",
                evidence={"low_precipitation_hours": dry_hours, "forecast_hours": len(rain)},
            ))

        heavy_hours = sum(1 for x in rain if x >= 10)
        if heavy_hours >= 3:
            risks.append(Risk(
                type="heavy_rain", level="high",
                title="Heavy rain signal",
                message="Several forecast hours show substantial precipitation. Check drainage, field access and crop vulnerability.",
                evidence={"heavy_rain_hours": heavy_hours, "threshold_mm_per_hour": 10},
            ))
        elif max(rain) >= 20:
            risks.append(Risk(
                type="heavy_rain", level="moderate",
                title="Intense rainfall signal",
                message="At least one forecast hour has intense precipitation. Monitor drainage and field conditions.",
                evidence={"max_precipitation_mm": max(rain), "threshold_mm_per_hour": 20},
            ))

    if temps and max(temps) >= 38:
        risks.append(Risk(
            type="heat", level="high",
            title="High temperature signal",
            message="Forecast temperatures reach a level that can increase crop water stress. Agronomic validation is recommended.",
            evidence={"max_temperature_c": max(temps), "threshold_c": 38},
        ))
    elif temps and max(temps) >= 35:
        risks.append(Risk(
            type="heat", level="moderate",
            title="Elevated temperature signal",
            message="Forecast temperatures may increase crop water demand. Monitor water availability and crop condition.",
            evidence={"max_temperature_c": max(temps), "threshold_c": 35},
        ))

    if wind and max(wind) >= 60:
        risks.append(Risk(
            type="wind", level="high",
            title="Strong wind signal",
            message="Forecast wind speeds may create operational and crop stress risks. Secure exposed equipment where appropriate.",
            evidence={"max_wind_kmh": max(wind), "threshold_kmh": 60},
        ))
    elif wind and max(wind) >= 45:
        risks.append(Risk(
            type="wind", level="moderate",
            title="Elevated wind signal",
            message="Forecast wind speeds may increase operational and crop stress risks.",
            evidence={"max_wind_kmh": max(wind), "threshold_kmh": 45},
        ))

    if humidity and max(humidity) >= 90 and rain and sum(1 for x in rain if x > 0) >= 6:
        risks.append(Risk(
            type="wet_conditions", level="moderate",
            title="Persistently wet conditions",
            message="High humidity combined with repeated precipitation may increase field moisture and crop-disease pressure. Agronomic validation is recommended.",
            evidence={"max_humidity_pct": max(humidity), "rainy_hours": sum(1 for x in rain if x > 0)},
        ))

    if et0 and rain:
        water_pressure = sum(et0) - sum(rain)
        if water_pressure >= 8:
            risks.append(Risk(
                type="water_stress", level="moderate",
                title="Atmospheric water-demand signal",
                message="Forecast evapotranspiration exceeds forecast precipitation over the analyzed period. Check soil moisture and irrigation availability.",
                evidence={"et0_sum_mm": round(sum(et0), 2), "precipitation_sum_mm": round(sum(rain), 2), "deficit_mm": round(water_pressure, 2)},
            ))

    return risks

def generated_at() -> datetime:
    return datetime.now(timezone.utc)
