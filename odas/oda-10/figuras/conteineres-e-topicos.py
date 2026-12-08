"""ODA 10, D-01: contêineres e tópicos da ODA 10."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1500, 640, "Contêineres e tópicos da ODA 10",
           "O Docker Compose executa dois contêineres na rede interna eventos-net do computador do aluno. O contêiner cliente roda o script "
           "verificar_kafka.py com a biblioteca confluent-kafka e publica e consome eventos com a chave patient_id. O contêiner kafka roda "
           "a imagem apache/kafka:4.2.2 em modo KRaft, com um único processo que é broker e controlador no endereço kafka:9092. O broker "
           "guarda o tópico hospital.resultados.v1 com três partições e os tópicos hospital.resultados.reentrega.v1 e "
           "hospital.resultados.v1.dlq com uma partição cada, sem publicar nenhuma porta no computador do aluno.")

f.fronteira(20, 20, 1460, 600, "azul", "Seu computador · Docker Compose", fundo="#FBFCFE")
f.fronteira(45, 75, 1410, 490, "roxo", "Rede interna eventos-net", fundo="#FBF8FE")
f.cartao(75, 270, 310, 112, "violeta", "codigo", "Contêiner cliente", ["verificar_kafka.py", "confluent-kafka"], mono=True)

f.fronteira(560, 120, 870, 410, "ciano", "Contêiner kafka · apache/kafka:4.2.2 em modo KRaft", fundo="#F4FAFC")
f.cartao(590, 270, 300, 112, "azulesc", "servidor", "Broker", ["kafka:9092", "broker e controlador"])
f.seta(389, 312, 586, 312)
f.seta(586, 344, 389, 344)
f.texto(472, 296, "publica e consome", "r", "middle")
f.texto(472, 372, "chave patient_id", "r", "middle")

topicos = [("hospital.resultados.v1", "3 partições"), ("hospital.resultados.reentrega.v1", "1 partição"),
           ("hospital.resultados.v1.dlq", "1 partição")]
for i, (nome, particoes) in enumerate(topicos):
    y = 170 + i * 115
    f.cartao(940, y, 470, 92, "ciano", "topico", nome, [particoes])
    f.seta(894, 326, 936, y + 46)
f.texto(750, 596, "nenhuma porta publicada no computador", "r", "middle")

if __name__ == "__main__":
    f.salvar(__file__)
