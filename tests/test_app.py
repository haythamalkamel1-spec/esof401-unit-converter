import json
import logging

import pytest

from app.converter import ConversionError, convert
from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# ---------- Conversion logic ----------
@pytest.mark.parametrize(
    "value, from_unit, to_unit, expected",
    [
        (10, "km", "mi", 6.2137),
        (1, "mi", "km", 1.6093),
        (1, "kg", "lb", 2.2046),
        (10, "lb", "kg", 4.5359),
        (100, "c", "f", 212),
        (212, "f", "c", 100),
    ],
)
def test_valid_conversions_both_directions(value, from_unit, to_unit, expected):
    assert convert(value, from_unit, to_unit) == pytest.approx(expected, abs=1e-4)


def test_zero_values():
    assert convert(0, "km", "mi") == 0
    assert convert(0, "kg", "lb") == 0
    assert convert(0, "c", "f") == 32


def test_negative_temperatures():
    assert convert(-40, "c", "f") == -40
    assert convert(-10, "c", "f") == 14
    assert convert(-4, "f", "c") == -20


def test_incompatible_units_raise_error():
    with pytest.raises(ConversionError, match="Incompatible"):
        convert(5, "km", "kg")


def test_unknown_unit_raises_error():
    with pytest.raises(ConversionError, match="Unknown unit"):
        convert(5, "km", "parsec")


# ---------- HTTP endpoints ----------
def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Unit Converter" in response.data
    assert b"swap-button" in response.data


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_convert_10_km_to_miles(client):
    response = client.get("/convert?value=10&from=km&to=mi")
    assert response.status_code == 200
    data = response.get_json()
    assert data["result"] == pytest.approx(6.2137, abs=1e-4)
    assert data["unit"] == "miles"


def test_convert_0_celsius_to_fahrenheit(client):
    response = client.get("/convert?value=0&from=c&to=f")
    assert response.status_code == 200
    assert response.get_json()["result"] == 32


def test_convert_negative_temperature(client):
    response = client.get("/convert?value=-40&from=f&to=c")
    assert response.status_code == 200
    assert response.get_json()["result"] == -40


@pytest.mark.parametrize(
    "query",
    [
        "/convert?from=km&to=mi",          # value missing
        "/convert?value=&from=km&to=mi",   # value empty
        "/convert?value=10&to=mi",         # from missing
        "/convert?value=10&from=km",       # to missing
    ],
)
def test_missing_values_return_400(client, query):
    response = client.get(query)
    assert response.status_code == 400
    assert "Missing" in response.get_json()["error"]


@pytest.mark.parametrize("bad_value", ["abc", "10km", "nan", "inf"])
def test_non_numeric_value_returns_400(client, bad_value):
    response = client.get(f"/convert?value={bad_value}&from=km&to=mi")
    assert response.status_code == 400
    assert "not a valid number" in response.get_json()["error"]


def test_incompatible_units_return_400(client):
    response = client.get("/convert?value=10&from=km&to=lb")
    assert response.status_code == 400
    assert "Incompatible" in response.get_json()["error"]


def test_value_too_large_returns_400(client):
    response = client.get("/convert?value=1e308&from=c&to=f")
    assert response.status_code == 400
    assert "too large" in response.get_json()["error"]


def test_unknown_unit_returns_400(client):
    response = client.get("/convert?value=10&from=km&to=yard")
    assert response.status_code == 400


def test_metrics_endpoint(client):
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data
    assert b"http_request_duration_seconds" in response.data


def test_logs_are_json(client, capsys):
    client.get("/convert?value=10&from=km&to=mi")
    client.get("/convert?value=abc&from=km&to=mi")
    lines = [line for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    levels = {json.loads(line)["level"] for line in lines}
    assert {"INFO", "WARNING"} <= levels


def test_unexpected_error_logged_as_error(client, monkeypatch, capsys):
    def broken_convert(*args):
        raise RuntimeError("boom")

    monkeypatch.setattr("app.main.convert", broken_convert)
    monkeypatch.setitem(app.config, "TESTING", False)  # let the error handler run
    monkeypatch.setitem(app.config, "PROPAGATE_EXCEPTIONS", False)
    response = client.get("/convert?value=1&from=km&to=mi")
    assert response.status_code == 500
    lines = [line for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    assert any(json.loads(line)["level"] == "ERROR" for line in lines)
