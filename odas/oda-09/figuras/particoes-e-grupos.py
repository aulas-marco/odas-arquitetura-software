"""ODA 09, D-02: um tópico de três partições lido por dois grupos."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1480, 620, "Um tópico de três partições lido por dois grupos",
           "Resultados publica seis eventos no tópico hospital.resultados.v1 usando a chave patient_id. A partição 0 recebe os exames "
           "E-101, E-103 e E-106 do paciente P-01 nos offsets 0, 1 e 2. A partição 1 recebe o exame E-104 do paciente P-03 e a partição 2 "
           "recebe os exames E-102 e E-105 do paciente P-02. Os grupos faturamento e notificacao leem as três partições, cada um com os "
           "próprios offsets confirmados, por isso cada grupo recebe os seis eventos.")

f.cartao(40, 262, 250, 96, "violeta", "documento", "Resultados", ["chave patient_id"], mono=True)
f.fronteira(335, 40, 655, 540, "ciano", "Tópico hospital.resultados.v1", fundo="#F4FAFC")
linhas = [("partição 0 · paciente P-01", ["E-101", "E-103", "E-106"], 120),
          ("partição 1 · paciente P-03", ["E-104"], 280),
          ("partição 2 · paciente P-02", ["E-102", "E-105"], 440)]
for rotulo, exames, y in linhas:
    f.texto(405, y - 14, rotulo, "s")
    for i in range(4):
        x = 405 + i * 145
        ocupado = i < len(exames)
        fundo, borda = ("#E7F5F9", "#1689AA") if ocupado else ("#FFFFFF", "#D9DEEA")
        traco = "" if ocupado else ' stroke-dasharray="6 5"'
        f.partes.append(f'<rect x="{x}" y="{y}" width="132" height="76" rx="10" fill="{fundo}" stroke="{borda}" stroke-width="2"{traco}/>')
        if ocupado:
            f.texto(x + 66, y + 32, exames[i], "t", "middle")
            f.texto(x + 66, y + 58, f"offset {i}", "s", "middle")
    f.seta(294, 310, 399, y + 38)

f.cartao(1060, 150, 390, 104, "verde", "banco", "Grupo faturamento", ["lê as três partições", "com offsets próprios"])
f.cartao(1060, 372, 390, 104, "roxo", "monitor", "Grupo notificacao", ["lê as três partições", "com offsets próprios"])
f.seta(994, 202, 1056, 202)
f.seta(994, 424, 1056, 424)
f.texto(1255, 540, "cada grupo recebe os seis eventos", "r", "middle")

if __name__ == "__main__":
    f.salvar(__file__)
