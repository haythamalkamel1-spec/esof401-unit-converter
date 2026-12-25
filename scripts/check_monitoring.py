"""Check that Prometheus scrapes the app and Grafana can read real data.

Run after `docker compose up` and `generate_traffic.py`:
    python scripts/check_monitoring.py
Exits with code 1 if a check fails.
"""

import base64
import json
import os
import sys
import time
import urllib.parse
import urllib.request

PROMETHEUS = "http://localhost:9090"
GRAFANA = "http://localhost:3000"
GRAFANA_USER = os.environ.get("GRAFANA_ADMIN_USER", "admin")
GRAFANA_PASSWORD = os.environ.get("GRAFANA_ADMIN_PASSWORD", "admin")


def get_json(url, auth=False):
    request = urllib.request.Request(url)
    if auth:
        token = base64.b64encode(f"{GRAFANA_USER}:{GRAFANA_PASSWORD}".encode()).decode()
        request.add_header("Authorization", f"Basic {token}")
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)


def prometheus_query(base_url, query, auth=False):
    url = base_url + "/api/v1/query?" + urllib.parse.urlencode({"query": query})
    return get_json(url, auth)["data"]["result"]


def wait_until(check, description, attempts=20, delay=3):
    for _ in range(attempts):
        try:
            if check():
                print(f"OK   {description}")
                return True
        except Exception:  # service not ready yet
            pass
        time.sleep(delay)
    print(f"FAIL {description}")
    return False


def target_is_up():
    targets = get_json(PROMETHEUS + "/api/v1/targets")["data"]["activeTargets"]
    for target in targets:
        print(f"     target {target['scrapeUrl']} health={target['health']}")
    return any(t["labels"].get("job") == "unit-converter" and t["health"] == "up" for t in targets)


def prometheus_has_200_and_400():
    statuses = {r["metric"]["status"]: r["value"][1] for r in prometheus_query(PROMETHEUS, "sum by (status) (http_requests_total)")}
    print(f"     Prometheus requests by status: {statuses}")
    return "200" in statuses and "400" in statuses


def grafana_dashboard_loaded():
    results = get_json(GRAFANA + "/api/search?query=Unit%20Converter", auth=True)
    print(f"     Grafana dashboards: {[d['title'] for d in results]}")
    return len(results) > 0


def grafana_reads_prometheus():
    proxy = GRAFANA + "/api/datasources/proxy/uid/prometheus"
    result = prometheus_query(proxy, "sum(http_requests_total)", auth=True)
    total = float(result[0]["value"][1]) if result else 0
    print(f"     total requests seen through Grafana: {total:.0f}")
    return total > 0


checks = [
    wait_until(target_is_up, "Prometheus target unit-converter is UP"),
    wait_until(prometheus_has_200_and_400, "Prometheus has 200 and 400 requests"),
    wait_until(grafana_dashboard_loaded, "Grafana dashboard is provisioned"),
    wait_until(grafana_reads_prometheus, "Grafana reads real data from Prometheus"),
]
sys.exit(0 if all(checks) else 1)
