import asyncio

from app.db import init_db
from app.core.config import settings
from app.services.alert_scheduler import alert_scheduler


async def main() -> None:
    init_db()
    await alert_scheduler(settings.alert_refresh_interval_seconds)


if __name__ == "__main__":
    asyncio.run(main())
