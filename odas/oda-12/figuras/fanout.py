"""ODA 12: fan-out do tópico SNS para duas filas."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1380, 500, "Fan-out do tópico para duas filas",
           "Resultados publica cada evento uma única vez no tópico hospital-resultados-disponiveis do SNS. O tópico entrega uma "
           "cópia a cada assinatura, de modo que a fila hospital-faturamento e a fila hospital-notificacao recebem o mesmo evento. "
           "Cada fila tem o próprio gatilho e aciona a própria função, faturamento ou notificacao. A indisponibilidade de uma "
           "função deixa as mensagens dela guardadas na própria fila sem atrasar a outra.")

W, H = 280, 100
f.cartao(40, 200, W, H, "violeta", "documento", "Resultados", ["publica uma vez"])
f.cartao(370, 190, W, H + 20, "violeta", "topico", "SNS", ["hospital-resultados-", "disponiveis"], mono=True)
f.cartao(720, 70, W + 20, H, "ciano", "fila", "SQS", ["hospital-faturamento"], mono=True)
f.cartao(720, 330, W + 20, H, "ciano", "fila", "SQS", ["hospital-notificacao"], mono=True)
f.cartao(1080, 70, 260, H, "azul", "lambda", "Função", ["faturamento"], mono=True)
f.cartao(1080, 330, 260, H, "azul", "lambda", "Função", ["notificacao"], mono=True)
f.seta(324, 250, 366, 250)
f.seta(654, 230, 716, 125)
f.seta(654, 270, 716, 375)
f.texto(668, 246, "uma cópia por", "r")
f.texto(668, 264, "assinatura", "r")
f.seta(1024, 120, 1076, 120)
f.seta(1024, 380, 1076, 380)
f.texto(1050, 102, "gatilho", "r", "middle")
f.texto(1050, 362, "gatilho", "r", "middle")

if __name__ == "__main__":
    f.salvar(__file__)
