# Layer 8 - Production Docker Image
FROM python:3.11-slim as builder

WORKDIR /app

# Install compiled dependencies required for PostgreSQL and Geolocation
RUN apt-get update && apt-get install -y libpq-dev gcc python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Final Production Stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime spatial libraries if needed locally by python packages
RUN apt-get update && apt-get install -y libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

RUN pip install --no-cache /wheels/*

# Mount application code safely
COPY ./app /app/app

# Fallback: Default to port 8000, wait to bind to 0.0.0.0
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
