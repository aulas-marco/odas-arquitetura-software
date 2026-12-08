"""ODA 12: um laudo enviado aciona a função."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1500, 330, "Um laudo enviado aciona a função",
           "Cinco cartões ligados da esquerda para a direita mostram o caminho do laudo. Resultados envia o laudo ao bucket "
           "hospital-laudos do S3, que publica um aviso de objeto criado na fila laudos-recebidos do SQS. O gatilho entrega o "
           "aviso à função registrar_laudo, que grava o laudo na tabela controle-laudos do DynamoDB. Uma chave sob bucket, fila "
           "e tabela marca os serviços simulados pelo Moto nesta ODA, enquanto a chave acima da função indica que o tratador "
           "registrar_laudo é código escrito pela equipe.")

xs = [40, 336, 632, 928, 1224]
W, H, y = 240, 100, 110
f.cartao(xs[0], y, W, H, "violeta", "documento", "Resultados", ["envia o laudo"])
f.cartao(xs[1], y, W, H, "roxo", "bucket", "S3", ["hospital-laudos"], mono=True)
f.cartao(xs[2], y, W, H, "ciano", "fila", "SQS", ["laudos-recebidos"], mono=True)
f.cartao(xs[3], y, W, H, "azul", "lambda", "Função", ["registrar_laudo"], mono=True)
f.cartao(xs[4], y, W, H, "verde", "banco", "DynamoDB", ["controle-laudos"], mono=True)
rotulos = ["envia", "aviso", "gatilho", "grava"]
for i in range(4):
    f.seta(xs[i] + W + 4, y + H / 2, xs[i + 1] - 6, y + H / 2)
    f.texto(xs[i] + W + 28, y + H / 2 - 12, rotulos[i], "r", "middle")
f.chave(xs[1], xs[2] + W, y + H + 18, "verde", "Simulados pelo Moto")
f.chave(xs[4], xs[4] + W, y + H + 18, "verde", "Simulado pelo Moto")
f.chave(xs[3], xs[3] + W, y - 30, "azul", "Código da equipe", abaixo=False)

if __name__ == "__main__":
    f.salvar(__file__)
