"""Percorre, num broker Kafka real, as decisões de entrega do Módulo 5.

Roda dentro do contêiner cliente, com `docker compose run --rm cliente`.
As sete seções numeradas cobrem tópico e partições, roteamento por chave,
grupos de consumidores, rebalanceamento, reentrega com consumidor
idempotente, atraso do grupo (lag) e dead-letter queue. Os eventos usam o
contrato ResultadoLaboratorialDisponibilizado.v1 da ODA 09.
"""

import json
import os
import sys
import threading
import time

from confluent_kafka import Consumer, KafkaException, Producer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

from contrato import ContratoInvalido, novo_evento, validar
from faturamento import FaturamentoIdempotente, FaturamentoIngenuo

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "kafka:9092")
TOPICO = "hospital.resultados.v1"
TOPICO_REENTREGA = "hospital.resultados.reentrega.v1"
TOPICO_DLQ = "hospital.resultados.v1.dlq"
BASE = {"bootstrap.servers": BOOTSTRAP, "log_level": 2}


def secao(numero, titulo):
    print(f"\n[{numero}] {titulo}", flush=True)


def consumidor(grupo, **extra):
    # Commit manual: o offset só avança quando o código chama commit().
    return Consumer({**BASE, "group.id": grupo, "auto.offset.reset": "earliest",
                     "enable.auto.commit": False, **extra})


def publicar(produtor, topico, chave, evento):
    confirmacao = {}

    def ao_entregar(erro, msg):
        confirmacao.update(erro=erro, particao=msg.partition(), offset=msg.offset())

    produtor.produce(topico, key=chave, value=json.dumps(evento), on_delivery=ao_entregar)
    produtor.flush(10)
    if confirmacao.get("erro") or not confirmacao:
        raise SystemExit(f"falha ao publicar {evento['event_id']}: {confirmacao.get('erro')}")
    return confirmacao["particao"], confirmacao["offset"]


def ler(grupo, topico, quantidade, ao_receber=None, limite=30):
    """Lê `quantidade` registros como membro de `grupo`, confirmando cada um depois de processar."""
    c = consumidor(grupo)
    c.subscribe([topico])
    lidos = []
    fim = time.time() + limite
    try:
        while len(lidos) < quantidade and time.time() < fim:
            msg = c.poll(0.5)
            if msg is None or msg.error():
                continue
            if ao_receber and ao_receber(msg) == "cair":
                return lidos, "caiu"
            lidos.append(msg)
            c.commit(message=msg, asynchronous=False)
    finally:
        c.close()
    return lidos, "ok"


def esperar_topicos(admin, nomes):
    for nome, futuro in admin.create_topics(nomes).items():
        try:
            futuro.result()
        except KafkaException as erro:
            raise SystemExit(f"o tópico {nome} já existe ({erro.args[0].name()}). "
                             "Execute docker compose down e docker compose up -d antes de repetir.")


class Membro(threading.Thread):
    """Membro de um grupo que registra cada atribuição de partições recebida no rebalanceamento."""

    def __init__(self, nome, grupo):
        super().__init__(daemon=True)
        self.nome, self.grupo = nome, grupo
        self.atribuicoes = []
        self.parar = threading.Event()

    def run(self):
        c = consumidor(self.grupo)
        c.subscribe([TOPICO], on_assign=lambda _c, ps: self.atribuicoes.append(sorted(p.partition for p in ps)))
        while not self.parar.is_set():
            c.poll(0.2)
        c.close()


def esperar(condicao, limite=30):
    fim = time.time() + limite
    while not condicao():
        if time.time() > fim:
            raise SystemExit("tempo esgotado esperando o rebalanceamento")
        time.sleep(0.2)


def main():
    admin = AdminClient(BASE)
    produtor = Producer({**BASE, "message.timeout.ms": 10000})

    secao(1, "Tópicos criados no broker")
    esperar_topicos(admin, [NewTopic(TOPICO, 3, 1), NewTopic(TOPICO_REENTREGA, 1, 1), NewTopic(TOPICO_DLQ, 1, 1)])
    metadados = admin.list_topics(timeout=10).topics
    for nome in (TOPICO, TOPICO_REENTREGA, TOPICO_DLQ):
        particoes = metadados[nome].partitions
        replicas = {len(p.replicas) for p in particoes.values()}
        print(f"  {nome}: partições {sorted(particoes)}, réplicas por partição {replicas.pop()}")

    secao(2, "Roteamento por chave, chave = patient_id")
    pedidos = [("E-101", "P-01"), ("E-102", "P-02"), ("E-103", "P-01"),
               ("E-104", "P-03"), ("E-105", "P-02"), ("E-106", "P-01")]
    por_paciente = {}
    for numero, (exame, paciente) in enumerate(pedidos, 1):
        particao, offset = publicar(produtor, TOPICO, paciente, novo_evento(numero, exame, paciente))
        por_paciente.setdefault(paciente, set()).add(particao)
        print(f"  evt-{numero:03d}  {exame}  chave {paciente}  -> partição {particao}, offset {offset}")
    for paciente, particoes in sorted(por_paciente.items()):
        print(f"  {paciente}: partições usadas {sorted(particoes)}")

    secao(3, "Dois grupos diferentes leem o tópico inteiro")
    for grupo in ("faturamento", "notificacao"):
        lidos, _ = ler(grupo, TOPICO, 6)
        ordem = sorted((m.partition(), m.offset()) for m in lidos)
        proximos = {p: o + 1 for p, o in ordem}  # o offset confirmado é o do próximo registro a ler
        print(f"  grupo {grupo:<12} leu {len(lidos)} eventos, offset confirmado por partição: "
              + ", ".join(f"{p} -> {o}" for p, o in sorted(proximos.items())))

    secao(4, "Rebalanceamento no grupo faturamento-escala, de 1 para 3 membros")
    membros = []
    for nome in ("m1", "m2", "m3"):
        antes = [len(m.atribuicoes) for m in membros]
        novo = Membro(nome, "faturamento-escala")
        novo.start()
        membros.append(novo)
        esperar(lambda: novo.atribuicoes and all(len(m.atribuicoes) > n for m, n in zip(membros, antes)))
        esperar(lambda: sorted(p for m in membros for p in m.atribuicoes[-1]) == [0, 1, 2])
        divisao = ", ".join(f"{m.nome} {m.atribuicoes[-1]}" for m in membros)
        print(f"  entra {nome}: {divisao}")
    for m in membros:
        m.parar.set()
        m.join()

    secao(5, "Falha antes do commit e reentrega")
    for numero, exame in enumerate(("E-301", "E-302", "E-303"), 1):
        publicar(produtor, TOPICO_REENTREGA, "P-04", novo_evento(300 + numero, exame, "P-04"))
    for faturamento in (FaturamentoIngenuo(), FaturamentoIdempotente()):
        grupo = "faturamento-" + ("ingenuo" if type(faturamento) is FaturamentoIngenuo else "idempotente")
        print(f"  {type(faturamento).__name__}, grupo {grupo}")

        def processar(msg, cair_em=None):
            evento = json.loads(msg.value())
            efeito = faturamento.processar(evento)
            print(f"    offset {msg.offset()}  {evento['exam_id']}  {efeito}")
            if evento["exam_id"] == cair_em:
                print("    ✗ o consumidor encerra depois da cobrança e antes do commit")
                return "cair"
            return None

        ler(grupo, TOPICO_REENTREGA, 3, lambda m: processar(m, cair_em="E-302"))
        print("    novo consumidor no mesmo grupo")
        ler(grupo, TOPICO_REENTREGA, 2, processar)
        print(f"    cobranças de E-302 no banco: {faturamento.cobrancas('E-302')}")

    secao(6, "Atraso do grupo faturamento depois de três publicações novas")
    novos = [(7, "E-107", "P-02"), (8, "E-108", "P-03")]
    for numero, exame, paciente in novos:
        publicar(produtor, TOPICO, paciente, novo_evento(numero, exame, paciente))
    invalido = novo_evento(9, "E-109", "P-01")
    invalido["result_status"] = "final"
    publicar(produtor, TOPICO, "P-01", invalido)
    c = consumidor("faturamento")
    particoes = [TopicPartition(TOPICO, p) for p in range(3)]
    total = 0
    for tp in c.committed(particoes, timeout=10):
        _, fim = c.get_watermark_offsets(tp, timeout=10)
        total += fim - tp.offset
        print(f"  partição {tp.partition}: fim do log {fim}, confirmado {tp.offset}, atraso {fim - tp.offset}")
    c.close()
    print(f"  atraso total do grupo: {total}")

    secao(7, "Evento fora do contrato enviado à dead-letter queue")
    recebidos = []

    def validar_ou_desviar(msg):
        evento = json.loads(msg.value())
        try:
            validar(evento)
            recebidos.append((msg.partition(), msg.offset(), evento["exam_id"], "cobrança registrada"))
        except ContratoInvalido as erro:
            produtor.produce(TOPICO_DLQ, key=msg.key(), value=msg.value(),
                             headers={"motivo": str(erro), "origem": f"{TOPICO}/{msg.partition()}/{msg.offset()}"})
            produtor.flush(10)
            recebidos.append((msg.partition(), msg.offset(), evento["exam_id"], f"enviado à DLQ: {erro}"))

    ler("faturamento", TOPICO, total, validar_ou_desviar)
    for particao, offset, exame, efeito in sorted(recebidos):
        print(f"  partição {particao}, offset {offset}  {exame}  {efeito}")
    lidos, _ = ler("auditoria-dlq", TOPICO_DLQ, 1)
    cabecalhos = {k: v.decode() for k, v in lidos[0].headers()}
    print(f"  na DLQ: {json.loads(lidos[0].value())['event_id']}, origem {cabecalhos['origem']}, "
          f"motivo \"{cabecalhos['motivo']}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
