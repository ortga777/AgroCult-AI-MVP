import asyncio
import logging

import httpx

from app.core.config import settings

HOURLY = ",".join([
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "et0_fao_evapotranspiration",
])

logger = logging.getLogger(__name__)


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

    last_error: Exception | None = None
    async with httpx.AsyncClient(timeout=20) as client:
        for attempt in range(3):
            try:
                response = await client.get(url, params=params)
                if response.status_code >= 500:
                    response.raise_for_status()
                response.raise_for_status()
                return response.json()
            except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError) as exc:
                last_error = exc
                if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code < 500:
                    raise
                if attempt == 2:
                    break
                delay = 2 ** attempt
                logger.warning("Open-Meteo request failed; retrying in %ss (attempt %s/3)", delay, attempt + 1)
                await asyncio.sleep(delay)

    raise RuntimeError("Open-Meteo forecast request failed after 3 attempts") from last_error
