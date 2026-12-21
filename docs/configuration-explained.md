# Configuration Explained (simple language)

## Dockerfile

| Line | What it means |
|------|---------------|
| `FROM python:3.11-slim` | Start from a small, official Linux image that already has Python 3.11. A fixed version makes builds reproducible. |
| `WORKDIR /app` | Every next command runs inside the `/app` folder of the container. |
| `COPY requirements.txt .` then `RUN pip install ...` | Install packages first. Docker caches this step, so rebuilding after a code change is fast. |
| `COPY app ./app` | Put our source code into the image. |
| `USER appuser` | Run the app as a normal user instead of root, which is safer. |
| `EXPOSE 5000` | Documents that the app listens on port 5000. |
| `HEALTHCHECK ...` | Docker calls `/health` every 30 s and marks the container unhealthy if it fails. |
| `CMD ["gunicorn", ...]` | The command that starts the app. gunicorn is a production web server (Flask's built-in server is only for development). |

## docker-compose.yml

| Line | What it means |
|------|---------------|
| `services:` | The list of containers to run together: `app`, `prometheus`, `grafana`. |
| `build: .` | Build the app image from the Dockerfile in this folder. |
| `image: prom/prometheus:v2.53.0` | Download a ready-made image with a fixed version. |
| `ports: - "5000:5000"` | Connect port 5000 on Windows to port 5000 in the container. |
| `volumes: - ./prometheus/prometheus.yml:/etc/...:ro` | Give the container our config file, read-only (`ro`). |
| `depends_on:` | Start order: app → Prometheus → Grafana. |
| `${GRAFANA_ADMIN_PASSWORD:?...}` | Read the password from the `.env` file. If it is missing, Compose stops with an error instead of using a weak default. |
| `grafana-data:` | A named volume so Grafana keeps its data when the container restarts. |

Inside Compose, containers reach each other by **service name** (e.g. `app:5000`, `prometheus:9090`).

## prometheus/prometheus.yml

| Line | What it means |
|------|---------------|
| `scrape_interval: 5s` | Collect metrics every 5 seconds. |
| `metrics_path: /metrics` | The URL path where the app publishes metrics. |
| `targets: ["app:5000"]` | Which container to read from. |

## Grafana provisioning

- `datasource.yml` – automatically adds Prometheus as a data source (`http://prometheus:9090`), so no manual clicking is needed.
- `dashboard.yml` – tells Grafana to load every dashboard JSON file from `/var/lib/grafana/dashboards`.
- `unit-converter.json` – the dashboard itself. Main queries (PromQL):
  - Total requests: `sum(http_requests_total)`
  - Error rate %: `100 * sum(rate(http_requests_total{status=~"4..|5.."}[1m])) / sum(rate(http_requests_total[1m]))` – the share of responses with a 4xx or 5xx status during the last minute.
  - p95 response time: `histogram_quantile(0.95, ...)` – 95 % of requests were faster than this value.

## .github/workflows/ci.yml

| Line | What it means |
|------|---------------|
| `on: push: branches: [main]` | Run the pipeline whenever code is pushed to `main`. |
| `runs-on: ubuntu-latest` | Use a fresh Linux machine provided by GitHub. |
| `needs: build` / `needs: test` | Make the stages run in order: build → test → docker. If one fails, the next does not start. |
| `actions/setup-python@v5` | Install Python 3.11 on the runner. |
| `pytest -v` | Run all tests; a failing test makes the pipeline red. |
| `docker build -t ...:${{ github.sha }}` | Build the image and tag it with the commit id. |
| Smoke test step | Start the container and call `/health` and `/convert` to prove the image really works. |
| `actions/upload-artifact@v4` | Save the image file so it can be downloaded from the pipeline run page. |

## app/main.py – metrics

- `Counter("http_requests_total", ..., ["method", "endpoint", "status"])` – a number that only goes up; one count per request, split by method, route and status code.
- `Histogram("http_request_duration_seconds", ...)` – records how long each request took, in buckets, so Grafana can compute averages and percentiles.
- `before_request` / `after_request` – Flask hooks that start a timer before each request and record the metrics after it.

## .gitignore

`.env`, virtual environments and key files are ignored so passwords and local files are never uploaded.
