"""Flask web application for the Unit Converter project.

Routes (only four):
  GET /         web page
  GET /health   application status as JSON
  GET /convert  ?value=10&from=km&to=mi  -> JSON result
  GET /metrics  Prometheus metrics
"""

import math
import time

from flask import Flask, Response, g, jsonify, render_template, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from werkzeug.exceptions import HTTPException

from app.converter import UNIT_CATEGORY, UNIT_NAMES, ConversionError, convert
from app.logging_config import setup_logging

app = Flask(__name__)
logger = setup_logging()

# ---- Prometheus metrics ----
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["endpoint"],
)


def endpoint_label():
    # Use the route pattern, not the raw URL, so unknown URLs
    # do not create an unlimited number of metric labels.
    return request.url_rule.rule if request.url_rule else "unknown"


@app.before_request
def start_timer():
    g.start_time = time.perf_counter()


@app.after_request
def record_metrics(response):
    endpoint = endpoint_label()
    if endpoint != "/metrics":  # do not count Prometheus' own scrapes
        duration = time.perf_counter() - g.get("start_time", time.perf_counter())
        REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
        REQUEST_DURATION.labels(endpoint).observe(duration)
    return response


def error_response(message, status_code):
    return jsonify({"error": message, "status": status_code}), status_code


@app.errorhandler(HTTPException)
def handle_http_error(error):
    logger.warning("HTTP error", extra={"details": {"path": request.path, "status": error.code}})
    return error_response(error.description, error.code)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    logger.error(
        "Unexpected server error",
        extra={"details": {"path": request.path, "error": repr(error)}},
    )
    return error_response("Internal server error", 500)


# ---- Routes ----
@app.get("/")
def index():
    return render_template("index.html", unit_category=UNIT_CATEGORY, unit_names=UNIT_NAMES)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/convert")
def convert_units():
    raw_value = request.args.get("value", "").strip()
    from_unit = request.args.get("from", "").strip().lower()
    to_unit = request.args.get("to", "").strip().lower()

    missing = [name for name, field in (("value", raw_value), ("from", from_unit), ("to", to_unit)) if not field]
    if missing:
        logger.warning("Missing parameters", extra={"details": {"missing": missing}})
        return error_response(f"Missing required parameter(s): {', '.join(missing)}.", 400)

    try:
        value = float(raw_value)
    except ValueError:
        value = None
    if value is None or not math.isfinite(value):
        logger.warning("Invalid number", extra={"details": {"value": raw_value}})
        return error_response(f"'{raw_value}' is not a valid number.", 400)

    try:
        result = convert(value, from_unit, to_unit)
    except ConversionError as error:
        logger.warning("Conversion rejected", extra={"details": {"reason": str(error)}})
        return error_response(str(error), 400)

    if not math.isfinite(result):
        logger.warning("Result too large", extra={"details": {"value": raw_value}})
        return error_response("The value is too large to convert.", 400)

    logger.info(
        "Conversion succeeded",
        extra={"details": {"value": value, "from": from_unit, "to": to_unit, "result": result}},
    )
    return jsonify(
        {
            "value": value,
            "from": from_unit,
            "to": to_unit,
            "result": result,
            "unit": UNIT_NAMES[to_unit],
        }
    )


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
