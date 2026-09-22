import httpx
from app.core.config import settings

HOURLY = ",".join([
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "et0_fao_evapotranspiration",
])

async def forecast(latitude: float, longitude: float, days: int = 7) -> dict:
    url = f"{settings.open_meteo_base_url.rstrip('/')}/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": HOURLY,
        "forecast_days": min(max(days, 1), 16),
        "timezone": "auto",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()
