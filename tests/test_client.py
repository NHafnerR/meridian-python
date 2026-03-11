"""Tests for MeridianClient using respx to mock HTTP."""

import httpx
import pytest
import respx

from meridian import AuthenticationError, MeridianClient, RateLimitError, NotFoundError

BASE = "https://api.meridianapi.io"

SNAPSHOT_RESPONSE = {
    "regime": {"label": "expansion", "confidence": 0.85},
    "indicators": [
        {
            "id": "UNRATE",
            "name": "Unemployment Rate",
            "category": "labor",
            "latest": {"date": "2025-01-01", "value": 4.4},
        }
    ],
    "as_of": "2025-01-15T12:00:00",
}

EXPLAIN_RESPONSE = {
    "series_id": "UNRATE",
    "period": "3m",
    "start_value": 4.0,
    "end_value": 4.4,
    "absolute_change": 0.4,
    "percent_change": 10.0,
}

COMPARE_RESPONSE = {
    "current_regime": {"label": "expansion", "confidence": 0.8},
    "periods": [{"id": "2008_crisis", "label": "2008 Crisis", "similarity": 0.25}],
}

SERIES_RESPONSE = [
    {"id": "UNRATE", "name": "Unemployment Rate", "category": "labor"},
    {"id": "CPIAUCSL", "name": "CPI", "category": "prices"},
]

SERIES_DATA_RESPONSE = {
    "series": {"id": "UNRATE", "name": "Unemployment Rate", "category": "labor"},
    "observations": [
        {"date": "2020-01-01", "value": 3.6},
        {"date": "2020-02-01", "value": 3.5},
    ],
    "count": 2,
}


@respx.mock
def test_snapshot():
    respx.get(f"{BASE}/v1/snapshot").mock(return_value=httpx.Response(200, json=SNAPSHOT_RESPONSE))
    client = MeridianClient(api_key="mrd_test")
    snap = client.snapshot(indicators=["UNRATE"])
    assert snap.regime.label == "expansion"
    assert snap.indicators[0].latest.value == 4.4


@respx.mock
def test_explain():
    respx.get(f"{BASE}/v1/explain").mock(return_value=httpx.Response(200, json=EXPLAIN_RESPONSE))
    client = MeridianClient(api_key="mrd_test")
    resp = client.explain("UNRATE", period="3m")
    assert resp.absolute_change == 0.4


@respx.mock
def test_compare():
    respx.get(f"{BASE}/v1/compare").mock(return_value=httpx.Response(200, json=COMPARE_RESPONSE))
    client = MeridianClient(api_key="mrd_test")
    resp = client.compare(compare_to=["2008_crisis"])
    assert resp.periods[0].similarity == 0.25


@respx.mock
def test_series():
    respx.get(f"{BASE}/v1/series").mock(return_value=httpx.Response(200, json=SERIES_RESPONSE))
    client = MeridianClient(api_key="mrd_test")
    series = client.series()
    assert len(series) == 2
    assert series[0].id == "UNRATE"


@respx.mock
def test_series_data():
    respx.get(f"{BASE}/v1/series/UNRATE").mock(return_value=httpx.Response(200, json=SERIES_DATA_RESPONSE))
    client = MeridianClient(api_key="mrd_test")
    data = client.series_data("UNRATE", start="2020-01-01")
    assert len(data.observations) == 2


@respx.mock
def test_auth_error():
    respx.get(f"{BASE}/v1/snapshot").mock(return_value=httpx.Response(401, json={"error": "Unauthorized"}))
    client = MeridianClient(api_key="bad_key")
    with pytest.raises(AuthenticationError):
        client.snapshot()


@respx.mock
def test_rate_limit():
    respx.get(f"{BASE}/v1/snapshot").mock(
        return_value=httpx.Response(429, headers={"Retry-After": "30"})
    )
    client = MeridianClient(api_key="mrd_test")
    with pytest.raises(RateLimitError) as exc_info:
        client.snapshot()
    assert exc_info.value.retry_after == 30.0


@respx.mock
def test_not_found():
    respx.get(f"{BASE}/v1/series/FAKE").mock(return_value=httpx.Response(404))
    client = MeridianClient(api_key="mrd_test")
    with pytest.raises(NotFoundError):
        client.series_data("FAKE")


@respx.mock
def test_context_manager():
    respx.get(f"{BASE}/v1/snapshot").mock(return_value=httpx.Response(200, json=SNAPSHOT_RESPONSE))
    with MeridianClient(api_key="mrd_test") as client:
        snap = client.snapshot()
    assert snap.regime.label == "expansion"
