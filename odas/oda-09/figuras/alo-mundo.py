"""ODA 09, D-01: um evento do produtor ao consumidor."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1500, 380, "Um evento do produtor ao consumidor",
           "O produtor Resultados publica o evento do exame E-101 no tópico hospital.resultados.v1, que tem uma única partição. "
           "O tópico grava o evento no offset 0 da partição 0, de onde o consumidor Faturamento o lê para registrar a cobrança do exame. "
           "Em seguida Faturamento confirma a leitura com o commit do offset 0. O registro continua gravado no tópico depois da leitura, "
           "porque ler um registro não o apaga da partição.")

f.cartao(40, 140, 250, 96, "violeta", "documento", "Resultados", ["produtor"])
f.fronteira(370, 60, 490, 260, "ciano", "Tópico hospital.resultados.v1", fundo="#F4FAFC")
f.texto(395, 130, "partição 0", "s")
for i in range(4):
    x = 395 + i * 110
    ocupado = i == 0
    fundo, borda = ("#E7F5F9", "#1689AA") if ocupado else ("#FFFFFF", "#D9DEEA")
    traco = "" if ocupado else ' stroke-dasharray="6 5"'
    f.partes.append(f'<rect x="{x}" y="150" width="96" height="76" rx="10" fill="{fundo}" stroke="{borda}" stroke-width="2"{traco}/>')
    f.texto(x + 48, 182, "E-101" if ocupado else "", "t", "middle")
    f.texto(x + 48, 208, f"offset {i}" if ocupado else "livre", "s", "middle")
f.texto(615, 280, "ler não apaga o registro", "r", "middle")
f.seta(294, 188, 391, 188)
f.texto(330, 176, "publica", "r", "middle")
f.cartao(930, 140, 260, 96, "verde", "banco", "Faturamento", ["consumidor"])
f.seta(864, 188, 926, 188)
f.texto(897, 176, "lê", "r", "middle")
f.cartao(1250, 140, 220, 96, "azul", "ciclo", "Commit", ["offset 0"], mono=True)
f.seta(1194, 188, 1246, 188)

if __name__ == "__main__":
    f.salvar(__file__)
