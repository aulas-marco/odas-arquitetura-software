"""Alô mundo do Kafka no caso hospitalar: um evento publicado e um evento consumido.

Resultados publica um único evento no tópico hospital.resultados.v1.
Faturamento lê o evento, registra a cobrança do exame e confirma a leitura (commit).
Ler não apaga o registro: o evento continua gravado no tópico depois da leitura.
"""

from contrato import novo_evento, validar
from log_particionado import Topico

if __name__ == "__main__":
    topico = Topico("hospital.resultados.v1", particoes=1)

    print("1. Resultados publica um evento")
    evento = novo_evento(1, "E-101", "P-01")
    registro = topico.publicar(evento["patient_id"], evento)
    for campo, valor in evento.items():
        print(f"   {campo:<17} {valor}")
    print(f"   gravado no tópico {topico.nome}, offset {registro.offset}")
    print(f"   eventos que Faturamento ainda não leu: {topico.atraso('faturamento')}")

    print("\n2. Faturamento lê o evento")
    for r in topico.ler("faturamento", 0):
        validar(r.valor)
        print(f"   recebeu o exame {r.valor['exam_id']} do paciente {r.valor['patient_id']} no offset {r.offset}")
        print(f"   registra a cobrança do exame {r.valor['exam_id']}")
        topico.confirmar("faturamento", r)
        print(f"   confirma a leitura do offset {r.offset} (commit)")
    print(f"   eventos que Faturamento ainda não leu: {topico.atraso('faturamento')}")

    print("\n3. O evento continua no tópico")
    print(f"   registros gravados no tópico: {len(topico.particoes[0])}")
    print(f"   eventos novos para Faturamento numa segunda leitura: {len(topico.ler('faturamento', 0))}")
