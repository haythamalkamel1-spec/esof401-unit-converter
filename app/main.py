"""Flask web application for the Unit Converter project."""

import time

from flask import Flask, Response, g, jsonify, render_template, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from werkzeug.exceptions import HTTPException

from app.converter import SUPPORTED_UNITS, ConversionError, convert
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


def _endpoint_label():
    # Use the route pattern (e.g. "/convert"), not the raw URL,
    # so random URLs do not create unlimited metric labels.
    return request.url_rule.rule if request.url_rule else "unknown"


@app.before_request
def start_timer():
    g.start_time = time.perf_counter()


@app.after_request
def record_metrics(response):
    endpoint = _endpoint_label()
    if endpoint != "/metrics":
        duration = time.perf_counter() - g.get("start_time", time.perf_counter())
        REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
        REQUEST_DURATION.labels(endpoint).observe(duration)
    return response


def error_response(message, status_code):
    return jsonify({"error": message, "status": status_code}), status_code


@app.errorhandler(HTTPException)
def handle_http_error(error):
    logger.warning(
        "HTTP error",
        extra={"details": {"path": request.path, "status": error.code}},
    )
    return error_response(error.description, error.code)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    logger.error(
        "Unexpected server error",
        extra={"details": {"path": request.path, "error": str(error)}},
    )
    return error_response("Internal server error", 500)


# ---- Routes ----
@app.route("/")
def index():
    return render_template("index.html", units=SUPPORTED_UNITS)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/convert", methods=["GET", "POST"])
def convert_units():
    # Accept JSON body (POST) or query string (GET).
    if request.method == "POST":
        data = request.get_json(silent=True)
        if data is None:
            logger.warning("Request body is not valid JSON")
            return error_response("Request body must be valid JSON", 400)
    else:
        data = request.args

    category = data.get("category")
    from_unit = data.get("from_unit")
    to_unit = data.get("to_unit")
    raw_value = data.get("value")

    missing = [
        name
        for name, field in [
            ("category", category),
            ("value", raw_value),
            ("from_unit", from_unit),
            ("to_unit", to_unit),
        ]
        if field in (None, "")
    ]
    if missing:
        logger.warning("Missing fields", extra={"details": {"missing": missing}})
        return error_response(f"Missing required fields: {', '.join(missing)}", 400)

    try:
        value = float(raw_value)
    except (TypeError, ValueError):
        logger.warning("Value is not a number", extra={"details": {"value": str(raw_value)}})
        return error_response("Value must be a number", 400)

    try:
        result = convert(str(category), value, str(from_unit), str(to_unit))
    except ConversionError as error:
        logger.warning("Conversion rejected", extra={"details": {"reason": str(error)}})
        return error_response(str(error), 400)

    logger.info(
        "Conversion succeeded",
        extra={
            "details": {
                "category": category,
                "from_unit": from_unit,
                "to_unit": to_unit,
                "value": value,
                "result": result,
            }
        },
    )
    return jsonify(
        {
            "category": category,
            "value": value,
            "from_unit": from_unit,
            "to_unit": to_unit,
            "result": result,
        }
    )


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
