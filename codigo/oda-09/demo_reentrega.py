"""Mostra a entrega pelo menos uma vez e o efeito no banco de Faturamento.

O consumidor confirma o offset só depois de processar. Na primeira execução
ele registra a cobrança de E-102 e cai antes do commit. A segunda execução,
no mesmo grupo, recomeça do último offset confirmado e recebe E-102 de novo.
O roteiro roda duas vezes: com o consumidor ingênuo e com o idempotente.
"""

from contrato import novo_evento
from faturamento import FaturamentoIdempotente, FaturamentoIngenuo
from log_particionado import Topico

GRUPO = "faturamento"


def executar(topico, consumidor, falhar_depois_de=None):
    for registro in topico.ler(GRUPO, 0):
        efeito = consumidor.processar(registro.valor)
        print(f"    offset {registro.offset}  {registro.valor['exam_id']}  {efeito}")
        if registro.valor["exam_id"] == falhar_depois_de:
            print("    ✗ o processo cai depois da cobrança e antes do commit")
            return
        topico.confirmar(GRUPO, registro)


def roteiro(consumidor):
    topico = Topico("hospital.resultados.v1", particoes=1)
    for numero, exame in enumerate(("E-101", "E-102", "E-103"), 1):
        topico.publicar("P-01", novo_evento(numero, exame, "P-01"))
    print(f"\n{type(consumidor).__name__}")
    print("  execução 1")
    executar(topico, consumidor, falhar_depois_de="E-102")
    print(f"  offset confirmado pelo grupo: {topico.confirmados[(GRUPO, 0)] - 1}")
    print("  execução 2, mesmo grupo, recomeça do offset 1")
    executar(topico, consumidor)
    print(f"  cobranças de E-102 no banco: {consumidor.cobrancas('E-102')}")


if __name__ == "__main__":
    print("Três eventos do paciente P-01 numa partição, commit depois do processamento")
    roteiro(FaturamentoIngenuo())
    roteiro(FaturamentoIdempotente())
