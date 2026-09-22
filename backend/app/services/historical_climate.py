from datetime import date, timedelta
import httpx
from app.core.config import settings

DAILY_VARS = ",".join([
    "temperature_2m_min",
    "temperature_2m_mean",
    "temperature_2m_max",
    "precipitation_sum",
    "et0_fao_evapotranspiration",
])

async def fetch_history(latitude: float, longitude: float, days: int = 365) -> dict:
    days = max(30, min(days, 3650))
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=days - 1)
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": DAILY_VARS,
        "timezone": "auto",
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(f"{settings.open_meteo_base_url}/v1/archive", params=params)
        response.raise_for_status()
        return response.json()
