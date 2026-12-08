"""O gatilho que liga uma fila a uma função, reproduzido em poucas linhas.

Na AWS, quem lê a fila e chama a função é o serviço Lambda, pelo mapeamento de origem
de eventos (event source mapping). A equipe só declara a fila, a função e o tamanho do lote.
O Moto simula as filas, mas não executa funções sem Docker. Por isso este arquivo faz o
papel do mapeamento: recebe um lote, monta o evento no formato da AWS e chama a função.
"""

import boto3


class Contexto:
    """Parte do objeto context que a AWS entrega à função."""

    def __init__(self, nome):
        self.function_name = nome


def acionar(fila_url, funcao, nome, lote=10):
    """Uma rodada do mapeamento: apaga a mensagem só se a função terminar sem erro."""
    sqs = boto3.client("sqs")
    recebidas = sqs.receive_message(QueueUrl=fila_url, MaxNumberOfMessages=lote,
                                    MessageSystemAttributeNames=["ApproximateReceiveCount"]).get("Messages", [])
    resultados = []
    for m in recebidas:
        evento = {"Records": [{"messageId": m["MessageId"], "body": m["Body"], "eventSource": "aws:sqs",
                               "attributes": m["Attributes"]}]}
        try:
            funcao(evento, Contexto(nome))
            sqs.delete_message(QueueUrl=fila_url, ReceiptHandle=m["ReceiptHandle"])
            resultados.append(("ok", m, None))
        except Exception as erro:  # a mensagem volta à fila quando o prazo de visibilidade acaba
            resultados.append(("falha", m, erro))
    return resultados
