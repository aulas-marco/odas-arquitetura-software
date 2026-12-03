# Capturas da ODA 10

Saídas literais de execuções reais do laboratório, gravadas em 03/12/2026.

- Docker: cliente 29.5.3 com Colima, Docker Compose 5.1.4
- Broker: `apache/kafka:4.2.2` em modo KRaft, com um único nó
- Cliente: `python:3.12-slim` com `confluent-kafka` 2.16.0, que usa a biblioteca librdkafka

## Arquivos

| Arquivo | Comando |
| --- | --- |
| `01-docker-compose-up.txt` | `docker compose up -d --wait` |
| `02-docker-compose-ps.txt` | `docker compose ps` depois da subida |
| `03-verificar-kafka-execucao-1.txt` | `docker compose run --rm cliente`, primeira execução |
| `04-verificar-kafka-repeticao-sem-reinicio.txt` | `docker compose run --rm cliente` repetido sem reiniciar o broker |
| `05-docker-compose-down.txt` | `docker compose down` |
| `06-verificar-kafka-execucao-2.txt` | `docker compose run --rm cliente` depois de `docker compose up -d --wait` |

As execuções 1 e 2 diferem só na seção [4], porque o coordenador do grupo distribui as três partições entre os membros numa ordem que muda de uma execução para outra. Nas duas execuções cada partição ficou com exatamente um dos três membros do grupo.
