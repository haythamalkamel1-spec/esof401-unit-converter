# 1. Start from a small official Python image (fixed version = reproducible).
FROM python:3.11-slim

# 2. Do not write .pyc files and print logs immediately.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. All following commands run inside /app in the container.
WORKDIR /app

# 4. Copy requirements first so Docker can cache the installed packages.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application code.
COPY app ./app

# 6. Run as a normal user, not root (better security).
RUN useradd --create-home appuser
USER appuser

# 7. The app listens on port 5000.
EXPOSE 5000

# 8. Docker checks /health every 30 seconds.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# 9. Start the production server (gunicorn). One worker keeps metrics simple.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "2", "app.main:app"]
