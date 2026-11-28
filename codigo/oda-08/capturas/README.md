# Capturas da ODA 08

Saídas literais de duas execuções reais do laboratório, cada uma a partir de uma pilha derrubada e subida de novo.

- Data: 28/11/2026
- Docker: cliente 29.5.3, servidor 29.5.2 (Colima)
- Python do host que roda `verificar_borda.py`: 3.13

## Imagens

| Componente | Imagem |
| --- | --- |
| Kong (DB-less) | `kong:3.9.1` |
| OpenTelemetry Collector | `otel/opentelemetry-collector-contrib:0.111.0` |
| Jaeger | `jaegertracing/all-in-one:1.62.0` |
| Elegibilidade | `python:3.12-slim` com fastapi 0.165.0, uvicorn 0.55.0, opentelemetry-sdk 1.45.2 e opentelemetry-exporter-otlp-proto-http 1.45.2 |

## Arquivos

| Arquivo | Comando |
| --- | --- |
| `01-docker-compose-up.txt` | `docker compose up -d --build` |
| `02-docker-compose-ps.txt` | `docker compose ps` após a primeira subida |
| `03-verificar-borda-execucao-1.txt` | `python verificar_borda.py`, primeira execução |
| `04-docker-compose-down.txt` | `docker compose down` entre as execuções |
| `05-docker-compose-up-segunda-subida.txt` | `docker compose up -d` |
| `06-docker-compose-ps-segunda-subida.txt` | `docker compose ps` após a segunda subida |
| `07-verificar-borda-execucao-2.txt` | `python verificar_borda.py`, segunda execução |
| `08-kong-healthcheck-passivo-log.txt` | linhas do log do Kong com os incrementos do healthcheck passivo (filtradas) |
| `09-docker-compose-down-v.txt` | `docker compose down -v` |

As saídas das duas execuções do script são idênticas.
