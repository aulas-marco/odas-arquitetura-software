"""Nova tentativa e dead-letter queue declaradas na própria fila.

A fila de Faturamento declara uma política de reenvio: depois de 3 recebimentos sem sucesso,
o SQS move a mensagem para hospital-faturamento-dlq. Ninguém escreve esse laço no código da função.
O evento evt-202 chega sem exam_id, falha em toda tentativa e termina na DLQ com o corpo
original, enquanto evt-201 e evt-203 geram cobrança.
O programa usa o Moto, que simula SNS, SQS e DynamoDB dentro do processo.
"""

import json

import boto3
from moto import mock_aws

import ambiente
import gatilho
from funcoes import consumidores
from infraestrutura import TOPICO, assinar, configurar_funcoes, criar_fila, mensagens

MAXIMO_DE_RECEBIMENTOS = 3
EVENTOS = [{"event_id": "evt-201", "exam_id": "E-201", "patient_id": "P-02"},
           {"event_id": "evt-202", "patient_id": "P-02"},
           {"event_id": "evt-203", "exam_id": "E-203", "patient_id": "P-02"}]


@mock_aws
def main():
    ambiente.preparar()
    sns = boto3.client("sns")
    topico_arn = sns.create_topic(Name=TOPICO)["TopicArn"]
    dlq_url, dlq_arn = criar_fila("hospital-faturamento-dlq")
    politica = {"deadLetterTargetArn": dlq_arn, "maxReceiveCount": str(MAXIMO_DE_RECEBIMENTOS)}
    fila_url, fila_arn = criar_fila("hospital-faturamento", VisibilityTimeout=0, RedrivePolicy=json.dumps(politica))
    assinar(topico_arn, fila_arn)
    configurar_funcoes()

    print(f"Fila hospital-faturamento: até {MAXIMO_DE_RECEBIMENTOS} recebimentos, depois hospital-faturamento-dlq")
    for evento in EVENTOS:
        sns.publish(TopicArn=topico_arn, Message=json.dumps(evento))
    print(f"Resultados publicou {len(EVENTOS)} eventos: evt-201, evt-202 sem exam_id, evt-203\n")

    rodada = 0
    while mensagens(fila_url):
        rodada += 1
        print(f"Rodada {rodada} do gatilho")
        entregues = gatilho.acionar(fila_url, consumidores.faturamento, "faturamento")
        if not entregues:
            print("   nada entregue: a mensagem que atingiu o limite foi movida para a DLQ")
        for situacao, m, erro in entregues:
            evento = json.loads(json.loads(m["Body"])["Message"])
            recebimentos = m["Attributes"]["ApproximateReceiveCount"]
            detalhe = "cobrança registrada" if situacao == "ok" else f"falha: {erro}"
            print(f"   {evento['event_id']}  recebimento {recebimentos}  {detalhe}")
        print(f"   na fila: {mensagens(fila_url)}   na DLQ: {mensagens(dlq_url)}")

    cobrancas = boto3.resource("dynamodb").Table("hospital-cobrancas").scan()["Items"]
    print(f"\nCobranças registradas: {', '.join(sorted(c['exam_id'] for c in cobrancas))}")
    na_dlq = boto3.client("sqs").receive_message(QueueUrl=dlq_url)["Messages"][0]
    print(f"Na DLQ: {json.loads(na_dlq['Body'])['Message']}")


if __name__ == "__main__":
    main()
