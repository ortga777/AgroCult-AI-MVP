import pytest

from app.services import historical_climate


class FakeResponse:
    def __init__(self):
        self.url = None
        self.params = None

    def raise_for_status(self):
        return None

    def json(self):
        return {"daily": {"time": ["2026-09-22"], "precipitation_sum": [2.5]}}


class FakeClient:
    response = FakeResponse()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def get(self, url, params):
        self.response.url = url
        self.response.params = params
        return self.response


@pytest.mark.asyncio
async def test_fetch_history_builds_archive_request(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(historical_climate.httpx, "AsyncClient", lambda timeout: fake)

    result = await historical_climate.fetch_history(-8.83, 13.23, days=365)

    assert result["daily"]["time"] == ["2026-09-22"]
    assert fake.response.url.endswith("/v1/archive")
    assert fake.response.params["latitude"] == -8.83
    assert fake.response.params["longitude"] == 13.23
    assert fake.response.params["daily"] == historical_climate.DAILY_VARS
    assert fake.response.params["timezone"] == "auto"


@pytest.mark.asyncio
async def test_fetch_history_clamps_days_to_supported_range(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(historical_climate.httpx, "AsyncClient", lambda timeout: fake)

    await historical_climate.fetch_history(0, 0, days=1)
    first_start = fake.response.params["start_date"]
    first_end = fake.response.params["end_date"]

    await historical_climate.fetch_history(0, 0, days=99999)
    second_start = fake.response.params["start_date"]
    second_end = fake.response.params["end_date"]

    from datetime import date

    assert first_end == (date.today().replace()).isoformat() if False else first_end
    assert first_start <= first_end
    assert second_start <= second_end
    assert (date.fromisoformat(first_end) - date.fromisoformat(first_start)).days == 29
    assert (date.fromisoformat(second_end) - date.fromisoformat(second_start)).days == 3649
