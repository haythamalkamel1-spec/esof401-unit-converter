# Configuration Explained (simple language)

## Dockerfile
| Line | Meaning |
|------|---------|
| `FROM python:3.11-slim` | Start from a small official image with Python 3.11. A fixed version makes builds reproducible. |
| `WORKDIR /app` | Run the next commands inside `/app` in the container. |
| `COPY requirements.txt .` + `RUN pip install ...` | Install packages first; Docker caches this layer so rebuilds are fast. |
| `COPY app ./app` | Copy the code, HTML, CSS and JavaScript. |
| `USER appuser` | Run as a normal user instead of root (safer). |
| `HEALTHCHECK ...` | Docker calls `/health` every 30 s. |
| `CMD ["gunicorn", ...]` | Start the production web server. One worker keeps the Prometheus counters in one process. |

## docker-compose.yml
| Line | Meaning |
|------|---------|
| `services: app / prometheus / grafana` | The three containers started together by `docker compose up --build`. |
| `build: .` | Build the app image from the Dockerfile. |
| `ports: "5000:5000"` | Windows port 5000 → container port 5000. |
| `volumes: ./prometheus/prometheus.yml:...:ro` | Give Prometheus our config file, read-only. |
| `depends_on` | Start order: app → Prometheus → Grafana. |
| `${GRAFANA_ADMIN_PASSWORD:-admin}` | Use the password from a local `.env` file, or `admin` if there is none. |
| `grafana-data` volume | Keeps Grafana data between restarts. |

Inside the Compose network, containers find each other by **service name**: `app:5000`, `prometheus:9090`.

## prometheus/prometheus.yml
- `scrape_interval: 5s` – read metrics every 5 seconds.
- `metrics_path: /metrics` and `targets: ["app:5000"]` – read `http://app:5000/metrics`.

## Grafana provisioning
- `grafana/provisioning/datasources/datasource.yml` – adds Prometheus (`http://prometheus:9090`, uid `prometheus`) automatically.
- `grafana/provisioning/dashboards/dashboard.yml` – loads every JSON dashboard from `/var/lib/grafana/dashboards`.
- `grafana/dashboards/unit-converter.json` – the dashboard. Main PromQL queries:
  - Requests by status code: `sum by (status) (rate(http_requests_total[1m]))`
  - Average response time: `sum(rate(http_request_duration_seconds_sum[1m])) / sum(rate(http_request_duration_seconds_count[1m]))` – total time ÷ number of requests.
  - Error rate %: `100 * sum(rate(http_requests_total{status=~"4..|5.."}[1m])) / sum(rate(http_requests_total[1m]))` – share of 4xx/5xx responses.

## app/main.py – metrics and logs
- `Counter("http_requests_total", ..., ["method", "endpoint", "status"])` – counts every request by route and status code.
- `Histogram("http_request_duration_seconds", ...)` – records how long each request took.
- `before_request` / `after_request` – start a timer before the request, record the metrics after it. `/metrics` itself is not counted.
- `app/logging_config.py` – every log line is one JSON object with `timestamp`, `level`, `message` and extra details.

## .github/workflows/ci.yml
| Line | Meaning |
|------|---------|
| `on: push / pull_request` | Run on every push and pull request. |
| `needs: build`, `needs: test` | Order the stages build → test → package. A failing test stops the image build. |
| `pytest -v` | Run all tests. |
| `docker compose up -d --build` + `check_monitoring.py` | Start the whole system in CI and prove Prometheus and Grafana work with real data. |
| `actions/upload-artifact@v5` | Save the Docker image on the run page. |

## .gitignore / .dockerignore
`.env`, virtual environments, caches and logs are never committed. `.dockerignore` keeps tests,
docs and secrets out of the Docker image.
