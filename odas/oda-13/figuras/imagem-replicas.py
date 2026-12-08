"""ODA 13: da imagem às réplicas atrás do Service."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1510, 580, "Da imagem às réplicas atrás do Service",
           "O Dockerfile produz a imagem hospital-api:1.0.0. A mesma imagem pode rodar como contêiner avulso com docker run "
           "ou ser carregada no cluster hospital-local com kind load. Dentro do cluster, o Deployment mantém duas réplicas "
           "da imagem, os Pods A e B. O Service, alcançado pelo endereço 127.0.0.1:18080, encaminha as requisições às duas "
           "réplicas sem que o cliente saiba quantos Pods existem.")

f.cartao(40, 60, 270, 96, "violeta", "documento", "Dockerfile", ["receita da imagem"])
f.cartao(380, 60, 300, 96, "roxo", "cubo", "Imagem", ["hospital-api:1.0.0"], mono=True)
f.cartao(760, 60, 300, 96, "cinza", "cubo", "Contêiner avulso", ["docker run"], mono=True)
f.seta(314, 108, 376, 108)
f.seta(684, 108, 756, 108)
f.fronteira(700, 190, 780, 360, "ciano", "Cluster hospital-local", fundo="#F4FAFC")
f.cartao(730, 250, 300, 96, "verde", "topico", "Service", ["127.0.0.1:18080"], mono=True)
f.cartao(730, 410, 300, 96, "azulesc", "documento", "Deployment", ["2 réplicas"])
f.fronteira(1120, 230, 340, 290, "azul", "Réplicas", fundo="#F2F6FE")
f.cartao(1140, 275, 300, 90, "azul", "cubo", "Pod A", ["hospital-api:1.0.0"], mono=True)
f.cartao(1140, 405, 300, 90, "azul", "cubo", "Pod B", ["hospital-api:1.0.0"], mono=True)
f.seta(1034, 298, 1116, 298, "encaminha", 1075, 285)
f.seta(1034, 458, 1116, 458, "mantém", 1075, 445, tracejada=True)
f.caminho("M530 160 L530 458 L726 458")
f.texto(545, 320, "kind load", "r")

if __name__ == "__main__":
    f.salvar(__file__)
