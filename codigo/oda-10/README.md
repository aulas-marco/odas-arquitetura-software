# ODA 10 · Kafka em execução

Laboratório com um broker Apache Kafka 4.2.2 em modo KRaft e um contêiner cliente que publica e consome eventos `ResultadoLaboratorialDisponibilizado.v1` da plataforma hospitalar. O cliente roda dentro do Docker, de modo que o computador do aluno não precisa do Python nem da biblioteca do Kafka.

## Subir o broker

```bash
docker compose up -d --wait
docker compose ps
```

O serviço `kafka` deve aparecer como `healthy`.

## Verificar

```bash
docker compose run --rm cliente
```

Na primeira execução, o Compose constrói a imagem do cliente com `confluent-kafka` 2.16.0. O script `cliente/verificar_kafka.py` percorre sete verificações numeradas, da criação dos tópicos até o desvio de um evento inválido para a dead-letter queue.

O script cria os tópicos a cada execução. Para repetir, derrube e suba o broker de novo, porque os tópicos ficam guardados no contêiner do Kafka até o `docker compose down`.

## Derrubar

```bash
docker compose down
```

## Portas do host

Nenhuma. O broker só aceita conexões da rede interna do Compose, onde o cliente o encontra pelo nome `kafka:9092`.
