"""ODA 12: do terceiro recebimento sem sucesso à DLQ."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1120, 480, "Do terceiro recebimento sem sucesso à DLQ",
           "O evento evt-202 chega sem exam_id à fila hospital-faturamento. A função faturamento recebe a mensagem e falha, "
           "de modo que a mensagem volta à fila quando o prazo de visibilidade acaba. Isso se repete nos recebimentos 1, 2 e 3. "
           "Na quarta tentativa de entrega o limite maxReceiveCount igual a 3 já foi atingido. O SQS então move a mensagem "
           "para a fila hospital-faturamento-dlq com o corpo original, sem que a função tenha código de nova tentativa.")

f.cartao(40, 80, 260, 100, "violeta", "documento", "evt-202", ["sem exam_id"])
f.cartao(370, 80, 330, 100, "ciano", "fila", "SQS", ["hospital-faturamento", "maxReceiveCount: 3"], mono=True)
f.cartao(790, 80, 290, 100, "azul", "lambda", "Função", ["faturamento falha"], mono=False)
f.seta(304, 130, 366, 130)
f.seta(704, 115, 786, 115, "recebe", 745, 100)
f.caminho("M786 150 C 750 190, 740 190, 704 150", cor="#B3261E")
f.texto(745, 218, "volta à fila", "r", "middle", cor="vermelho")
f.texto(745, 236, "recebimentos 1, 2 e 3", "r", "middle", cor="vermelho")
f.cartao(370, 330, 330, 100, "cinza", "fila", "DLQ", ["hospital-faturamento-dlq"], mono=True)
f.caminho("M535 184 L535 326", tracejada=True, cor="#B3261E")
f.texto(552, 262, "4ª tentativa: limite atingido,", "r", cor="vermelho")
f.texto(552, 280, "o SQS move a mensagem", "r", cor="vermelho")

if __name__ == "__main__":
    f.salvar(__file__)
