"""Estado fora da réplica: duas réplicas da API de elegibilidade e uma tabela gerenciada.

As réplicas A e B não guardam nada na própria memória. Toda solicitação vira um item
na tabela hospital-elegibilidade do DynamoDB, e qualquer réplica responde pelo mesmo paciente.
A escrita condicional recusa a segunda gravação da mesma chave de idempotência.
O programa usa o Moto, que simula a API do DynamoDB dentro do processo.
"""

import boto3
from boto3.dynamodb.conditions import Key
from moto import mock_aws

import ambiente

TABELA = "hospital-elegibilidade"


def criar_tabela(dynamodb):
    return dynamodb.create_table(
        TableName=TABELA,
        KeySchema=[{"AttributeName": "patient_id", "KeyType": "HASH"},
                   {"AttributeName": "request_id", "KeyType": "RANGE"}],
        AttributeDefinitions=[{"AttributeName": "patient_id", "AttributeType": "S"},
                              {"AttributeName": "request_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )


class Replica:
    """Uma réplica da API: só conhece o nome da tabela, nunca o estado de outra réplica."""

    def __init__(self, nome):
        self.nome = nome
        self.tabela = boto3.resource("dynamodb").Table(TABELA)

    def registrar(self, patient_id, request_id, exame):
        try:
            self.tabela.put_item(
                Item={"patient_id": patient_id, "request_id": request_id, "exame": exame,
                      "protocolo": f"PROT-{request_id}", "registrado_por": self.nome},
                ConditionExpression="attribute_not_exists(request_id)",
            )
            return f"protocolo PROT-{request_id} criado"
        except self.tabela.meta.client.exceptions.ConditionalCheckFailedException:
            return f"solicitação {request_id} já registrada, nenhum protocolo novo"

    def consultar(self, patient_id):
        return self.tabela.query(KeyConditionExpression=Key("patient_id").eq(patient_id))["Items"]


@mock_aws
def main():
    ambiente.preparar()
    tabela = criar_tabela(boto3.resource("dynamodb"))
    print(f"Tabela {TABELA}, modo de capacidade: {tabela.billing_mode_summary['BillingMode']}")

    a, b = Replica("réplica A"), Replica("réplica B")

    print("\n1. As solicitações chegam a réplicas diferentes")
    print(f"   réplica A, P-01, REQ-001: {a.registrar('P-01', 'REQ-001', 'hemograma')}")
    print(f"   réplica B, P-01, REQ-002: {b.registrar('P-01', 'REQ-002', 'glicemia')}")
    print(f"   réplica A, P-02, REQ-003: {a.registrar('P-02', 'REQ-003', 'raio-x')}")

    print("\n2. A réplica B consulta o paciente P-01")
    for item in b.consultar("P-01"):
        print(f"   {item['request_id']}  {item['exame']:<10} {item['protocolo']}  gravado pela {item['registrado_por']}")

    print("\n3. O portal repete REQ-001 depois de um tempo esgotado, agora na réplica B")
    print(f"   réplica B, P-01, REQ-001: {b.registrar('P-01', 'REQ-001', 'hemograma')}")
    print(f"   solicitações de P-01 na tabela: {len(b.consultar('P-01'))}")


if __name__ == "__main__":
    main()
