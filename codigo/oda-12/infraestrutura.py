"""Recursos compartilhados pelos programas de fan-out e DLQ da ODA 12."""

import os

import boto3

TOPICO = "hospital-resultados-disponiveis"


def criar_tabela(nome, chave="event_id"):
    boto3.client("dynamodb").create_table(
        TableName=nome, KeySchema=[{"AttributeName": chave, "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": chave, "AttributeType": "S"}], BillingMode="PAY_PER_REQUEST")


def criar_fila(nome, **atributos):
    sqs = boto3.client("sqs")
    url = sqs.create_queue(QueueName=nome, Attributes={k: str(v) for k, v in atributos.items()})["QueueUrl"]
    arn = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    return url, arn


def assinar(topico_arn, fila_arn):
    boto3.client("sns").subscribe(TopicArn=topico_arn, Protocol="sqs", Endpoint=fila_arn)


def mensagens(fila_url):
    a = boto3.client("sqs").get_queue_attributes(QueueUrl=fila_url, AttributeNames=["ApproximateNumberOfMessages"])
    return int(a["Attributes"]["ApproximateNumberOfMessages"])


def configurar_funcoes():
    os.environ["TABELA_FATURAMENTO"] = "hospital-cobrancas"
    os.environ["TABELA_AVISOS"] = "hospital-avisos"
    criar_tabela("hospital-cobrancas")
    criar_tabela("hospital-avisos")
