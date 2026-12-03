"""Mostra a partição escolhida pela chave e a leitura por grupos de consumidores.

Resultados publica seis eventos de três pacientes com a chave patient_id.
Os eventos do mesmo paciente caem na mesma partição, em offsets crescentes.
Faturamento e Notificação são grupos diferentes e cada um lê os seis eventos.
Dentro do grupo de Faturamento, dois membros dividem as três partições.
"""

from contrato import novo_evento
from log_particionado import Topico, dividir_particoes

PEDIDOS = [("E-101", "P-01"), ("E-102", "P-02"), ("E-103", "P-01"),
           ("E-104", "P-03"), ("E-105", "P-02"), ("E-106", "P-01")]

if __name__ == "__main__":
    topico = Topico("hospital.resultados.v1", particoes=3)
    print(f"Resultados publica 6 eventos no tópico {topico.nome}, chave = patient_id")
    for numero, (exame, paciente) in enumerate(PEDIDOS, 1):
        r = topico.publicar(paciente, novo_evento(numero, exame, paciente))
        print(f"  {r.valor['event_id']}  {exame}  chave {paciente}  -> partição {r.particao}, offset {r.offset}")

    print("\nOrdem lida em cada partição")
    for i, particao in enumerate(topico.particoes):
        eventos = ", ".join(f"{r.valor['exam_id']} ({r.chave})" for r in particao) or "vazia"
        print(f"  partição {i}: {eventos}")

    print("\nDois grupos diferentes, um membro em cada")
    for grupo in ("faturamento", "notificacao"):
        lidos = [r for i in range(3) for r in topico.ler(grupo, i)]
        print(f"  grupo {grupo:<12} leu {len(lidos)} eventos")

    print("\nGrupo faturamento com dois membros")
    for membro, particoes in dividir_particoes(3, ["faturamento-1", "faturamento-2"]).items():
        exames = [r.valor["exam_id"] for i in particoes for r in topico.ler("faturamento", i)]
        print(f"  {membro}  partições {particoes}  exames {', '.join(exames)}")
