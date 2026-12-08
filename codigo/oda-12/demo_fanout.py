"""Fan-out: um evento publicado uma vez, entregue a uma fila por consumidor.

Resultados publica dois eventos no tópico SNS hospital-resultados-disponiveis.
As filas de Faturamento e de Notificação assinam o tópico e recebem uma cópia de cada evento.
Cada fila aciona a própria função, e a falta de uma não atrasa a outra.
O programa usa o Moto, que simula SNS, SQS e DynamoDB dentro do processo.
"""

import json

import boto3
from moto import mock_aws

import ambiente
import gatilho
from funcoes import consumidores
from infraestrutura import TOPICO, assinar, configurar_funcoes, criar_fila, mensagens

EVENTOS = [{"event_id": "evt-001", "exam_id": "E-101", "patient_id": "P-01"},
           {"event_id": "evt-002", "exam_id": "E-102", "patient_id": "P-02"}]


@mock_aws
def main():
    ambiente.preparar()
    sns = boto3.client("sns")
    topico_arn = sns.create_topic(Name=TOPICO)["TopicArn"]
    filas = {}
    for nome in ("hospital-faturamento", "hospital-notificacao"):
        filas[nome], arn = criar_fila(nome)
        assinar(topico_arn, arn)
    configurar_funcoes()

    print(f"1. Resultados publica {len(EVENTOS)} eventos no tópico {TOPICO}")
    for evento in EVENTOS:
        sns.publish(TopicArn=topico_arn, Message=json.dumps(evento))
        print(f"   {evento['event_id']}  {evento['exam_id']}  {evento['patient_id']}")
    assinaturas = sns.list_subscriptions_by_topic(TopicArn=topico_arn)["Subscriptions"]
    print(f"   assinaturas do tópico: {len(assinaturas)}")

    print("\n2. Cada fila recebeu uma cópia de cada evento")
    for nome, url in filas.items():
        print(f"   {nome:<21} {mensagens(url)} mensagens")

    print("\n3. Notificação está fora do ar, e só Faturamento é acionado")
    resultado = gatilho.acionar(filas["hospital-faturamento"], consumidores.faturamento, "faturamento")
    print(f"   faturamento processou {sum(1 for r in resultado if r[0] == 'ok')} eventos")
    for nome, url in filas.items():
        print(f"   {nome:<21} {mensagens(url)} mensagens")

    print("\n4. Notificação volta e processa o que ficou guardado na própria fila")
    resultado = gatilho.acionar(filas["hospital-notificacao"], consumidores.notificacao, "notificacao")
    print(f"   notificacao processou {sum(1 for r in resultado if r[0] == 'ok')} eventos")
    avisos = boto3.resource("dynamodb").Table("hospital-avisos").scan()["Items"]
    for aviso in sorted(avisos, key=lambda a: a["event_id"]):
        print(f"   aviso para {aviso['patient_id']}: {aviso['texto']}")
    cobrancas = boto3.resource("dynamodb").Table("hospital-cobrancas").scan()["Items"]
    print(f"   cobranças registradas por Faturamento: {len(cobrancas)}")


if __name__ == "__main__":
    main()
