"""Função que registra cada laudo recebido no bucket de laudos.

Recebe o aviso do S3 dentro de uma mensagem da fila e grava o laudo na tabela de controle.
O aviso de teste que o S3 envia ao configurar a notificação não tem Records e é ignorado.
Os nomes da tabela e da região chegam por variável de ambiente, nunca pelo código.
"""

import json
import os
from urllib.parse import unquote_plus

import boto3


def lambda_handler(event, context):
    tabela = boto3.resource("dynamodb").Table(os.environ["TABELA_LAUDOS"])
    registrados = 0
    for record in event.get("Records", []):
        aviso_s3 = json.loads(record["body"])
        for r in aviso_s3.get("Records", []):
            chave = unquote_plus(r["s3"]["object"]["key"])  # o S3 codifica a chave no aviso, como numa URL
            tabela.put_item(Item={"chave": chave, "bucket": r["s3"]["bucket"]["name"],
                                  "tamanho": r["s3"]["object"]["size"], "status": "registrado"})
            registrados += 1
    return {"statusCode": 200, "registrados": registrados}
