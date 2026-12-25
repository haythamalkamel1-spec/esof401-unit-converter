# Unit Converter – From Code to Production

ESOF401 individual term project by **Haitham Al Kamel**.

A small Flask website that converts **kilometers ↔ miles**, **kilograms ↔ pounds** and
**Celsius ↔ Fahrenheit**. It is tested with pytest, packaged with Docker, built by a
GitHub Actions pipeline, and monitored with Prometheus and Grafana.

[![CI](https://github.com/haythamalkamel1-spec/esof401-unit-converter/actions/workflows/ci.yml/badge.svg)](https://github.com/haythamalkamel1-spec/esof401-unit-converter/actions/workflows/ci.yml)

## Architecture

```mermaid
flowchart LR
    user[Browser] -- "HTTP :5000" --> app
    traffic[generate_traffic.py] -- "200 and 400 requests" --> app
    subgraph compose[Docker Compose network]
        app["Flask app (gunicorn)<br/>/ · /health · /convert · /metrics"]
        prom["Prometheus :9090"]
        graf["Grafana :3000"]
        prom -- "scrape app:5000/metrics every 5s" --> app
        graf -- "PromQL queries" --> prom
    end
    user -- "dashboards :3000" --> graf
```

## Routes

| Route | Description |
|-------|-------------|
| `GET /` | Web page (value, conversion type, from/to units, swap button, convert button) |
| `GET /health` | `{"status": "ok"}` |
| `GET /convert?value=10&from=km&to=mi` | `{"value": 10.0, "from": "km", "to": "mi", "result": 6.2137, "unit": "miles"}` |
| `GET /metrics` | Prometheus metrics (`http_requests_total`, `http_request_duration_seconds`) |

Unit codes: `km`, `mi`, `kg`, `lb`, `c`, `f`.
Zero and negative values are accepted. Invalid input returns **HTTP 400** with a JSON message:
missing parameter, value that is not a number, unknown unit, or incompatible units
(for example `km` → `kg`).

Logs are JSON lines with the levels `INFO`, `WARNING` and `ERROR`:

```json
{"timestamp": "2026-12-25T17:12:07Z", "level": "WARNING", "logger": "unit_converter", "message": "Conversion rejected", "reason": "Incompatible units: cannot convert distance (km) to weight (kg)."}
```

## Requirements

- Git
- Docker Desktop (includes Docker Compose) – for the full system
- Python 3.11 – only to run the tests or the app without Docker

## Run everything with Docker Compose

```powershell
git clone https://github.com/haythamalkamel1-spec/esof401-unit-converter.git
cd esof401-unit-converter
docker compose up --build
```

| Service | URL | Notes |
|---------|-----|-------|
| Website | http://localhost:5000 | |
| Prometheus | http://localhost:9090 | Status → Targets shows `unit-converter` UP |
| Grafana | http://localhost:3000 | login `admin` / `admin` (local only), dashboard **ESOF401 Unit Converter Monitoring - Haitham Al Kamel** |

To use your own Grafana password, copy `.env.example` to `.env` and edit it before
starting. `.env` is ignored by Git.

Stop with `Ctrl+C`, then `docker compose down`.

## Generate traffic for the dashboard

In a second terminal, while Compose is running:

```powershell
python scripts/generate_traffic.py --rounds 50
python scripts/check_monitoring.py
```

The first script sends successful (200) and invalid (400) requests. The second checks that
the Prometheus target is UP and that Grafana can read the data.

## Run the tests (without Docker)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -v
```

Run the app without Docker: `python -m app.main`, then open http://localhost:5000.

## CI/CD pipeline

`.github/workflows/ci.yml` runs on every push and pull request:

1. **build** – installs dependencies, checks that the app loads, validates `docker-compose.yml`.
2. **test** – runs `pytest`. If a test fails, the pipeline stops here.
3. **package** – builds the Docker image, starts the full Compose stack, generates traffic,
   checks Prometheus and Grafana, and uploads the image as a pipeline artifact.

## Project structure

```
app/                  Flask app: main.py, converter.py, logging_config.py, templates/, static/
tests/                pytest tests
prometheus/           prometheus.yml (scrape configuration)
grafana/              provisioning (data source + dashboard provider) and dashboard JSON
scripts/              generate_traffic.py, check_monitoring.py
docs/                 configuration notes, AI assistance statement, screenshots
.github/workflows/    ci.yml
Dockerfile, docker-compose.yml, requirements.txt, requirements-dev.txt
```

## Documentation

- [Configuration explained](docs/configuration-explained.md)
- [AI assistance statement](docs/ai-assistance.md)
- [Screenshots](docs/screenshots/)
