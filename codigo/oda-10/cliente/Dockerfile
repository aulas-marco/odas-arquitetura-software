FROM python:3.12-slim
WORKDIR /app
RUN python -m pip install --no-cache-dir confluent-kafka==2.16.0
COPY contrato.py faturamento.py verificar_kafka.py ./
RUN useradd --create-home --uid 10001 app
USER app
CMD ["python", "verificar_kafka.py"]
