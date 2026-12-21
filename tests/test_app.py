import pytest

from app.converter import ConversionError, convert
from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# ---- Conversion logic ----
def test_distance_km_to_m():
    assert convert("distance", 1, "km", "m") == 1000


def test_distance_mi_to_km():
    assert convert("distance", 1, "mi", "km") == pytest.approx(1.609344)


def test_weight_kg_to_lb():
    assert convert("weight", 1, "kg", "lb") == pytest.approx(2.204623, rel=1e-6)


def test_temperature_c_to_f():
    assert convert("temperature", 100, "c", "f") == 212


def test_temperature_f_to_k():
    assert convert("temperature", 32, "f", "k") == pytest.approx(273.15)


def test_temperature_below_absolute_zero():
    with pytest.raises(ConversionError):
        convert("temperature", -300, "c", "k")


def test_unknown_category():
    with pytest.raises(ConversionError):
        convert("volume", 1, "l", "ml")


# ---- HTTP endpoints ----
def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Unit Converter" in response.data


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_convert_get_success(client):
    response = client.get("/convert?category=distance&value=5&from_unit=km&to_unit=m")
    assert response.status_code == 200
    assert response.get_json()["result"] == 5000


def test_convert_post_success(client):
    response = client.post(
        "/convert",
        json={"category": "weight", "value": 1000, "from_unit": "g", "to_unit": "kg"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] == 1


def test_convert_missing_field(client):
    response = client.get("/convert?category=distance&value=5&from_unit=km")
    assert response.status_code == 400
    assert "to_unit" in response.get_json()["error"]


def test_convert_value_not_a_number(client):
    response = client.get("/convert?category=distance&value=abc&from_unit=km&to_unit=m")
    assert response.status_code == 400


def test_convert_unknown_unit(client):
    response = client.get("/convert?category=distance&value=1&from_unit=km&to_unit=parsec")
    assert response.status_code == 400


def test_convert_invalid_json(client):
    response = client.post("/convert", data="not json", content_type="application/json")
    assert response.status_code == 400


def test_unknown_route_returns_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert response.get_json()["status"] == 404


def test_wrong_method_returns_405(client):
    response = client.delete("/convert")
    assert response.status_code == 405


def test_metrics_endpoint(client):
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data
    assert b"http_request_duration_seconds" in response.data
