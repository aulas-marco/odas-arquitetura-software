"""ODA 09, D-03: queda entre o efeito e o commit."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1500, 560, "Queda entre o efeito e o commit",
           "Na partição do paciente P-01, o exame E-101 ocupa o offset 0 e já foi confirmado pelo grupo faturamento. Os exames E-102 "
           "e E-103 ocupam os offsets 1 e 2. O consumidor lê E-102 no offset 1 e registra a cobrança de E-102. O processo cai antes do "
           "commit do offset 1, por isso um novo consumidor do mesmo grupo volta a ler a partir do offset 1 e recebe E-102 outra vez.")

f.fronteira(40, 30, 620, 200, "ciano", "Partição do paciente P-01", fundo="#F4FAFC")
for i, (exame, confirmado) in enumerate((("E-101", True), ("E-102", False), ("E-103", False))):
    x = 70 + i * 190
    fundo, borda = ("#E6F5F2", "#168272") if confirmado else ("#E7F5F9", "#1689AA")
    f.partes.append(f'<rect x="{x}" y="90" width="170" height="80" rx="10" fill="{fundo}" stroke="{borda}" stroke-width="2"/>')
    f.texto(x + 85, 124, exame, "t", "middle")
    f.texto(x + 85, 150, f"offset {i}" + (" · confirmado" if confirmado else ""), "s", "middle")

passos = [("violeta", "documento", "1. Lê E-102", ["no offset 1"]),
          ("verde", "banco", "2. Cobra E-102", ["grava a cobrança"]),
          ("cinza", "chave", "3. Processo cai", ["sem commit", "do offset 1"]),
          ("azul", "ciclo", "4. Nova leitura", ["outro consumidor", "do mesmo grupo"]),
          ("roxo", "documento", "5. Recebe E-102", ["outra vez"])]
for i, (cor, icone, titulo, linhas) in enumerate(passos):
    x = 40 + i * 290
    f.cartao(x, 330, 260, 104, cor, icone, titulo, linhas)
    if i < 4:
        f.seta(x + 264, 382, x + 286, 382)
f.texto(620, 470, "a cobrança já foi gravada e o offset 1 segue sem commit", "r", "middle", cor="vermelho")
f.seta(330, 174, 170, 326)
f.caminho("M1045 326 L1045 285 L420 285 L420 176", tracejada=True)
f.texto(735, 274, "a leitura do grupo recomeça no offset 1", "r", "middle")

if __name__ == "__main__":
    f.salvar(__file__)
