"""Mostra o que acontece com a partição quando um evento viola o contrato.

Um publicador atualizado manda o campo novo result_status, que o contrato v1
não conhece. Com nova tentativa sem limite, o consumidor tenta o mesmo offset
para sempre e os eventos seguintes da partição esperam. Com dead-letter queue
(DLQ), o evento inválido é copiado para outro tópico com o motivo, o offset é
confirmado e a partição volta a andar.
"""

from contrato import ContratoInvalido, novo_evento, validar
from faturamento import FaturamentoIdempotente
from log_particionado import Topico

GRUPO = "faturamento"
TENTATIVAS_POR_RODADA = 3


def preparar():
    topico = Topico("hospital.resultados.v1", particoes=1)
    topico.publicar("P-02", novo_evento(1, "E-201", "P-02"))
    invalido = novo_evento(2, "E-202", "P-02")
    invalido["result_status"] = "final"
    topico.publicar("P-02", invalido)
    for numero, exame in ((3, "E-203"), (4, "E-204")):
        topico.publicar("P-02", novo_evento(numero, exame, "P-02"))
    return topico


def consumir(topico, dlq):
    faturamento = FaturamentoIdempotente()
    for registro in topico.ler(GRUPO, 0):
        try:
            faturamento.processar(validar(registro.valor))
            print(f"    offset {registro.offset}  {registro.valor['exam_id']}  cobrança registrada")
        except ContratoInvalido as erro:
            if dlq is None:
                for tentativa in range(1, TENTATIVAS_POR_RODADA + 1):
                    print(f"    offset {registro.offset}  {registro.valor['exam_id']}  tentativa {tentativa}: {erro}")
                print("    ... o consumidor volta ao mesmo offset na próxima rodada")
                return
            dlq.publicar(registro.chave, {"evento": registro.valor, "motivo": str(erro),
                                          "origem": f"{topico.nome}/0/{registro.offset}"})
            print(f"    offset {registro.offset}  {registro.valor['exam_id']}  enviado à DLQ: {erro}")
        topico.confirmar(GRUPO, registro)


if __name__ == "__main__":
    print("Quatro eventos do paciente P-02, o segundo com um campo fora do contrato v1")

    print("\nNova tentativa sem limite")
    topico = preparar()
    consumir(topico, dlq=None)
    print(f"  atraso do grupo (lag): {topico.atraso(GRUPO)} eventos sem confirmação a partir do offset 1")

    print("\nDead-letter queue")
    topico = preparar()
    dlq = Topico("hospital.resultados.v1.dlq", particoes=1)
    consumir(topico, dlq)
    print(f"  atraso do grupo (lag): {topico.atraso(GRUPO)}")
    guardado = dlq.particoes[0][0].valor
    print(f"  na DLQ: {guardado['evento']['event_id']}, origem {guardado['origem']}, motivo \"{guardado['motivo']}\"")
