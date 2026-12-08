"""Funções de Faturamento e Notificação, cada uma ligada à própria fila.

As duas recebem o mesmo evento publicado no tópico SNS. O SNS embrulha o evento
num envelope, e o campo Message traz o texto original publicado por Resultados.
"""

import json
import os

import boto3

CAMPOS = ("event_id", "exam_id", "patient_id")


def abrir_envelope(record):
    envelope = json.loads(record["body"])
    evento = json.loads(envelope["Message"])
    faltando = [c for c in CAMPOS if c not in evento]
    if faltando:
        raise ValueError(f"campo obrigatório ausente: {', '.join(faltando)}")
    return evento


def faturamento(event, context):
    tabela = boto3.resource("dynamodb").Table(os.environ["TABELA_FATURAMENTO"])
    for record in event["Records"]:
        evento = abrir_envelope(record)
        tabela.put_item(Item={"event_id": evento["event_id"], "exam_id": evento["exam_id"], "valor_centavos": 4500})


def notificacao(event, context):
    tabela = boto3.resource("dynamodb").Table(os.environ["TABELA_AVISOS"])
    for record in event["Records"]:
        evento = abrir_envelope(record)
        tabela.put_item(Item={"event_id": evento["event_id"], "patient_id": evento["patient_id"],
                              "texto": f"O resultado do exame {evento['exam_id']} está disponível."})
