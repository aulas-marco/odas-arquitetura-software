"""Topologia da ODA 12: serviços simulados pelo Moto e funções acionadas pelo gatilho."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1460, 800, "Topologia da ODA 12",
           "Tudo roda num único processo Python no computador do aluno. Na primeira linha, o bucket hospital-laudos do S3 publica "
           "um aviso de objeto criado na fila hospital-laudos-recebidos. O gatilho.py entrega o aviso à função registrar_laudo, que grava "
           "na tabela hospital-controle-laudos. Nas linhas de baixo, o tópico hospital-resultados-disponiveis do SNS copia cada evento "
           "para as filas hospital-faturamento e hospital-notificacao. Cada fila aciona a própria função, que grava na tabela "
           "hospital-cobrancas ou na tabela hospital-avisos. Depois de três recebimentos sem sucesso, a fila de Faturamento move a mensagem "
           "para a fila hospital-faturamento-dlq. Filas, tópico, bucket e tabelas são simulados pelo Moto em memória. O gatilho.py e as "
           "funções são código Python dos programas e fazem o papel do serviço Lambda.")

f.fronteira(20, 20, 1420, 760, "azul", "Seu computador · um processo Python", fundo="#FBFCFE")
f.fronteira(45, 70, 660, 690, "verde", "Moto · mensageria simulada", fundo="#F3FBF9")
f.fronteira(725, 70, 340, 690, "azul", "Código dos programas", fundo="#F2F6FE")
f.fronteira(1085, 70, 330, 690, "verde", "Moto · tabelas", fundo="#F3FBF9")

W, H = 270, 90
y1, y2, y3, y4 = 120, 330, 480, 630
f.cartao(65, y1, W, H, "roxo", "bucket", "S3", ["hospital-laudos"], mono=True)
f.cartao(375, y1, W, H, "ciano", "fila", "SQS", ["laudos-recebidos"], mono=True)
f.cartao(65, (y2 + y3) / 2 - 10, W, H + 20, "violeta", "topico", "SNS", ["hospital-resultados-", "disponiveis"], mono=True)
f.cartao(375, y2, W, H, "ciano", "fila", "SQS", ["hospital-faturamento"], mono=True)
f.cartao(375, y3, W, H, "ciano", "fila", "SQS", ["hospital-notificacao"], mono=True)
f.cartao(375, y4, W, H, "cinza", "fila", "DLQ", ["faturamento-dlq"], mono=True)

f.seta(339, y1 + H / 2, 371, y1 + H / 2)
f.texto(200, y1 + H + 26, "aviso de objeto criado", "r", "middle")
ys = (y2 + y3) / 2 + H / 2
f.seta(339, ys, 371, y2 + H / 2)
f.seta(339, ys, 371, y3 + H / 2)
f.texto(200, ys + 80, "uma cópia por assinatura", "r", "middle")
f.caminho(f"M649,{y2 + H / 2} C 690,{y2 + H / 2} 690,{y4 + H / 2} 651,{y4 + H / 2}", tracejada=True, cor="#B3261E")
f.texto(365, y4 + 34, "após 3 recebimentos", "r", "end", cor="vermelho")
f.texto(365, y4 + 54, "sem sucesso", "r", "end", cor="vermelho")

for y, nome in ((y1, "registrar_laudo"), (y2, "faturamento"), (y3, "notificacao")):
    f.cartao(740, y, 310, H, "azul", "lambda", "Função", [nome], mono=True)
f.cartao(740, y4, 310, H, "azulesc", "ciclo", "gatilho.py", ["lê cada fila e chama a função", "no lugar do serviço Lambda"])
for y in (y1, y2, y3):
    f.seta(649, y + H / 2, 736, y + H / 2)

for y, nome in ((y1, "controle-laudos"), (y2, "hospital-cobrancas"), (y3, "hospital-avisos")):
    f.cartao(1100, y, 300, H, "verde", "banco", "DynamoDB", [nome], mono=True)
    f.seta(1054, y + H / 2, 1096, y + H / 2)

if __name__ == "__main__":
    f.salvar(__file__)
