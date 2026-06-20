# Use a light-weight Python base image
FROM python:3.10-slim

# Create a non-privileged user and group for runtime security
RUN groupadd -g 1000 appuser && useradd -u 1000 -g appuser -s /bin/sh appuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Adjust permissions to allow appuser access
RUN chown -R appuser:appuser /app
USER appuser

# Default to running the backend, but can be overridden
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
