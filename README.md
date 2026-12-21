# Unit Converter – From Code to Production

ESOF401 individual term project.
Student: **STUDENT_NAME** – ID: **STUDENT_ID**

A small Flask web application that converts **distance**, **temperature** and **weight**
units. It is tested with pytest, packaged with Docker, built by a GitHub Actions pipeline,
and monitored with Prometheus and Grafana.

![CI](https://github.com/GITHUB_USERNAME/esof401-unit-converter/actions/workflows/ci.yml/badge.svg)

## Features

| Endpoint   | Method      | Description                                   |
|------------|-------------|-----------------------------------------------|
| `/`        | GET         | Web interface (HTML form)                     |
| `/health`  | GET         | Health check, returns `{"status": "ok"}`      |
| `/convert` | GET or POST | Converts a value (see examples below)         |
| `/metrics` | GET         | Prometheus metrics                            |

Supported units:

- **distance**: mm, cm, m, km, in, ft, yd, mi
- **weight**: mg, g, kg, t, oz, lb
- **temperature**: c, f, k

Invalid input returns a JSON error with the right HTTP status code:
`400` (missing field, value not a number, unknown unit/category, below absolute zero),
`404` (unknown page), `405` (wrong HTTP method), `500` (unexpected error).

All logs are structured JSON lines with `INFO`, `WARNING` or `ERROR` levels, for example:

```json
{"timestamp": "...", "level": "INFO", "logger": "unit_converter", "message": "Conversion succeeded", "category": "distance", "result": 5000.0}
```

## Project structure

```
app/                  Flask application (main.py, converter.py, logging_config.py, templates/)
tests/                pytest tests
prometheus/           Prometheus scrape configuration
grafana/              Grafana data source, dashboard provider and dashboard JSON
scripts/              generate_traffic.ps1 – sends good and bad requests
docs/                 architecture diagram, configuration notes, report outline
.github/workflows/    ci.yml – GitHub Actions pipeline
Dockerfile            how to build the application image
docker-compose.yml    runs app + Prometheus + Grafana together
```

## Requirements

- Git
- Python 3.11 (only to run locally without Docker)
- Docker Desktop (includes Docker Compose)

## Run locally without Docker (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
python -m app.main
```

Open http://localhost:5000

## Run the full system with Docker Compose

```powershell
Copy-Item .env.example .env      # then edit .env and set your own Grafana password
docker compose up -d --build
docker compose ps
```

| Service     | URL                    |
|-------------|------------------------|
| Application | http://localhost:5000  |
| Prometheus  | http://localhost:9090  |
| Grafana     | http://localhost:3000  |

Generate traffic (successful and failing requests) for the dashboard:

```powershell
.\scripts\generate_traffic.ps1 -Rounds 60
```

Then open Grafana → Dashboards → **Unit Converter - STUDENT_NAME (STUDENT_ID)**.

Stop everything:

```powershell
docker compose down
```

## API examples

```powershell
curl.exe "http://localhost:5000/convert?category=distance&value=5&from_unit=km&to_unit=m"
curl.exe -X POST http://localhost:5000/convert -H "Content-Type: application/json" -d '{\"category\":\"temperature\",\"value\":100,\"from_unit\":\"c\",\"to_unit\":\"f\"}'
```

## CI/CD pipeline

`.github/workflows/ci.yml` runs on every push to `main`:

1. **build** – installs dependencies and checks the app loads.
2. **test** – runs `pytest`.
3. **docker** – builds the Docker image, starts it and calls `/health` and `/convert`,
   then saves the image and uploads it as a pipeline artifact.

## Security

Passwords are never stored in the repository. The Grafana password is read from a local
`.env` file, which is listed in `.gitignore`. Only `.env.example` (with a placeholder) is committed.

## Documentation

- [Architecture diagram](docs/architecture.md)
- [Configuration explained](docs/configuration-explained.md)
- [Report outline and required screenshots](docs/report-outline.md)
- [AI assistance log](docs/ai-assistance.md)
