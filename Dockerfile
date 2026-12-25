# 1. Small official Python image with a fixed version (reproducible builds).
FROM python:3.11-slim

# 2. No .pyc files, and print logs immediately.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Work inside /app in the container.
WORKDIR /app

# 4. Install dependencies first so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application code (HTML, CSS and JS are inside app/).
COPY app ./app

# 6. Run as a normal user instead of root.
RUN useradd --create-home appuser
USER appuser

# 7. The app listens on port 5000.
EXPOSE 5000

# 8. Docker checks /health every 30 seconds.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# 9. Production web server. One worker keeps Prometheus counters in one process.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "app.main:app"]
