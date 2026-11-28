FROM python:3.12-slim

WORKDIR /app

RUN python -m pip install --no-cache-dir \
    fastapi==0.165.0 \
    uvicorn==0.55.0 \
    opentelemetry-sdk==1.45.2 \
    opentelemetry-exporter-otlp-proto-http==1.45.2

COPY app.py ./

RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
