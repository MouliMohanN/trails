# Stage 1 - App 1 (Items API - Redis cache)
FROM python:3.12-slim AS app1
WORKDIR /code
COPY app1/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app1/ .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Stage 2 - App 2 (Records API - Redis counters)
FROM python:3.12-slim AS app2
WORKDIR /code
COPY app2/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app2/ .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
