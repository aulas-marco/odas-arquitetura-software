"""Prepara o ambiente simulado da AWS para os programas da ODA 11.

O Moto intercepta as chamadas do boto3 e responde dentro do próprio processo.
As credenciais abaixo são falsas de propósito: nenhuma chamada sai da máquina.
"""

import os

REGIAO = "us-east-1"


def preparar():
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_DEFAULT_REGION"] = REGIAO
    os.environ.pop("AWS_PROFILE", None)
    os.environ.pop("AWS_ENDPOINT_URL", None)
