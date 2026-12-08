"""Topologia da ODA 13: imagem, nó do kind, cluster e caminho de uma requisição."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1600, 840, "Topologia da ODA 13",
           "Tudo roda no computador do aluno, onde o comando docker build cria a imagem hospital-api:1.0.0 no Docker. Em seguida, o comando kind load "
           "copia a imagem para dentro do nó do kind. O nó é um contêiner Docker chamado hospital-local-control-plane e contém o "
           "cluster Kubernetes inteiro. O plano de controle recebe os comandos do kubectl e reconcilia o Deployment. No namespace "
           "hospital, o Deployment mantém duas réplicas com a configuração APP_ENV vinda do ConfigMap. O HPA declara de duas a cinco réplicas. "
           "O Service hospital-api, do tipo NodePort na porta 30080, encaminha as requisições aos dois Pods que passam na readiness. "
           "Para testar, o curl chama o endereço 127.0.0.1:18080 do computador, porta que o kind liga à porta 30080 do nó.")

f.fronteira(20, 20, 1560, 800, "azul", "Seu computador", fundo="#FBFCFE")
f.cartao(50, 110, 300, 92, "violeta", "codigo", "Terminal", ["docker build", "kind load"], mono=True)
f.cartao(50, 330, 300, 92, "violeta", "codigo", "kubectl", ["apply, rollout, undo"], mono=True)
f.cartao(50, 600, 300, 92, "violeta", "monitor", "curl", ["127.0.0.1:18080"], mono=True)

f.fronteira(390, 70, 1165, 730, "roxo", "Docker", fundo="#FBF8FE")
f.cartao(420, 110, 330, 92, "roxo", "cubo", "Imagem", ["hospital-api:1.0.0"], mono=True)
f.seta(354, 156, 416, 156)
f.fronteira(420, 250, 1110, 530, "ciano", "Nó do kind · contêiner hospital-local-control-plane", fundo="#F4FAFC")
f.seta(585, 206, 585, 246, "kind load", 597, 232, "start")

f.cartao(450, 310, 290, 100, "azulesc", "ciclo", "Plano de controle", ["API do Kubernetes", "e controladores"])
f.seta(354, 376, 446, 360)

f.fronteira(780, 300, 725, 455, "verde", "Namespace hospital", fundo="#F3FBF9")
f.cartao(985, 345, 320, 92, "verde", "topico", "Service", ["hospital-api", "NodePort 30080"], mono=True)
f.cartao(810, 490, 320, 92, "azul", "cubo", "Pod A", ["readiness e liveness"])
f.cartao(1160, 490, 320, 92, "azul", "cubo", "Pod B", ["readiness e liveness"])
f.seta(1080, 441, 975, 486, "encaminha", 1000, 470, "end")
f.seta(1210, 441, 1315, 486)
f.cartao(810, 640, 320, 92, "azulesc", "documento", "Deployment", ["2 réplicas", "APP_ENV do ConfigMap"])
f.cartao(1160, 640, 320, 92, "cinza", "engrenagem", "HPA", ["de 2 a 5 réplicas"])
f.seta(970, 636, 970, 586, tracejada=True)
f.seta(1080, 636, 1250, 586, "mantém", 1170, 622, "start", tracejada=True)

f.caminho("M705 414 L705 686 L806 686", tracejada=True)
f.texto(640, 470, "reconcilia", "r", "middle")
f.caminho("M354 646 L760 646 L760 391 L981 391")
f.texto(432, 630, "porta 18080 do computador", "r")
f.texto(432, 668, "ligada à porta 30080 do nó", "r")

if __name__ == "__main__":
    f.salvar(__file__)
