"""Alô mundo das funções disparadas por eventos: um laudo enviado, uma função acionada.

Resultados envia o laudo do exame E-101 ao bucket. O S3 publica um aviso na fila
hospital-laudos-recebidos, o gatilho entrega o aviso à função registrar_laudo e a
função grava o laudo na tabela de controle. Ninguém chamou a função diretamente.
O programa usa o Moto, que simula S3, SQS e DynamoDB dentro do processo.
"""

import json
import os

import boto3
from moto import mock_aws

import ambiente
import gatilho
from funcoes import registrar_laudo

BUCKET, FILA, TABELA = "hospital-laudos", "hospital-laudos-recebidos", "hospital-controle-laudos"


def montar_infraestrutura():
    s3, sqs, dynamodb = boto3.client("s3"), boto3.client("sqs"), boto3.client("dynamodb")
    s3.create_bucket(Bucket=BUCKET)
    fila_url = sqs.create_queue(QueueName=FILA)["QueueUrl"]
    fila_arn = sqs.get_queue_attributes(QueueUrl=fila_url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    s3.put_bucket_notification_configuration(Bucket=BUCKET, NotificationConfiguration={
        "QueueConfigurations": [{"QueueArn": fila_arn, "Events": ["s3:ObjectCreated:*"]}]})
    dynamodb.create_table(TableName=TABELA, KeySchema=[{"AttributeName": "chave", "KeyType": "HASH"}],
                          AttributeDefinitions=[{"AttributeName": "chave", "AttributeType": "S"}],
                          BillingMode="PAY_PER_REQUEST")
    os.environ["TABELA_LAUDOS"] = TABELA  # configuração da função, como na AWS
    return fila_url


def mensagens_na_fila(fila_url):
    atributos = boto3.client("sqs").get_queue_attributes(QueueUrl=fila_url,
                                                         AttributeNames=["ApproximateNumberOfMessages"])
    return int(atributos["Attributes"]["ApproximateNumberOfMessages"])


@mock_aws
def main():
    ambiente.preparar()
    fila_url = montar_infraestrutura()
    s3 = boto3.client("s3")

    print("1. Resultados envia o laudo ao bucket")
    s3.put_object(Bucket=BUCKET, Key="laudos/E-101.txt", Body="Exame E-101, paciente P-01: hemograma.")
    print(f"   objeto laudos/E-101.txt no bucket {BUCKET}")

    print("\n2. O S3 publica um aviso na fila")
    print(f"   mensagens em {FILA}: {mensagens_na_fila(fila_url)}")
    espiadas = boto3.client("sqs").receive_message(QueueUrl=fila_url, MaxNumberOfMessages=10, VisibilityTimeout=0)
    for m in espiadas["Messages"]:
        aviso = json.loads(m["Body"])
        if "Records" in aviso:
            print(f"   {aviso['Records'][0]['eventName']}, chave no aviso {aviso['Records'][0]['s3']['object']['key']}")
        else:
            print(f"   {aviso['Event']}, aviso de teste enviado quando a notificação foi configurada")

    print("\n3. O gatilho aciona a função registrar_laudo")
    for situacao, mensagem, _ in gatilho.acionar(fila_url, registrar_laudo.lambda_handler, "registrar_laudo"):
        tipo = "laudo" if "Records" in json.loads(mensagem["Body"]) else "aviso de teste, ignorado"
        print(f"   execução da função: {situacao} ({tipo})")
    print(f"   mensagens em {FILA}: {mensagens_na_fila(fila_url)}")

    print("\n4. A tabela de controle tem o laudo")
    item = boto3.resource("dynamodb").Table(TABELA).get_item(Key={"chave": "laudos/E-101.txt"})["Item"]
    print(f"   {item['chave']}  {item['tamanho']} bytes  status {item['status']}")


if __name__ == "__main__":
    main()
