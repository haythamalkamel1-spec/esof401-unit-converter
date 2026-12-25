"""Structured JSON logging: every log line is one JSON object."""

import json
import logging
import sys
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Extra fields passed with logger.info("...", extra={"details": {...}})
        details = getattr(record, "details", None)
        if details:
            log_entry.update(details)
        return json.dumps(log_entry)


class StdoutHandler(logging.StreamHandler):
    """Always writes to the current sys.stdout (also works when tests replace it)."""

    @property
    def stream(self):
        return sys.stdout

    @stream.setter
    def stream(self, value):
        pass


def setup_logging():
    handler = StdoutHandler()
    handler.setFormatter(JsonFormatter())

    logger = logging.getLogger("unit_converter")
    logger.setLevel(logging.INFO)
    logger.handlers = [handler]
    logger.propagate = False
    return logger
