import requests
import pytest

from weather.api_client import fetch_weather_data


class DummyResponse:
    """Lightweight fake for requests.Response used in tests.

    It implements `raise_for_status` and `json` which are used by
    `fetch_weather_data`.
    """

    def __init__(self, json_data=None, status=200):
        self._json = json_data or {"ok": True}
        self.status_code = status

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise requests.HTTPError(f"Status {self.status_code}")

    def json(self):
        return self._json


def test_fetch_weather_data_success(monkeypatch):
    """When the HTTP request succeeds, return the parsed JSON.

    The test monkeypatches `requests.get` inside `weather.api_client` to a
    fake function that asserts required params are passed and returns a
    `DummyResponse` with a 200 status.
    """

    def fake_get(url, params=None, timeout=None):
        # The real function builds 'latitude' and 'hourly' into params
        assert params is not None
        assert "latitude" in params
        assert "hourly" in params
        return DummyResponse({"result": "ok"}, 200)

    monkeypatch.setattr("weather.api_client.requests.get", fake_get)

    data = fetch_weather_data(url="https://example.test", latitude=0.0, longitude=0.0)
    assert data == {"result": "ok"}


def test_fetch_weather_data_http_error(monkeypatch):
    """When the HTTP layer raises an HTTPError, `fetch_weather_data` raises
    a RuntimeError to surface the problem to callers.
    """

    def fake_get(url, params=None, timeout=None):
        return DummyResponse({"error": "server"}, 500)

    monkeypatch.setattr("weather.api_client.requests.get", fake_get)

    with pytest.raises(RuntimeError):
        fetch_weather_data(url="https://example.test", latitude=0.0, longitude=0.0)
