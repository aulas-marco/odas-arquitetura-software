"""Compara onde a mesma política (correlação e log) pode morar.

A mesma requisição, com o identificador req-42, passa por quatro locais: o
gateway, um serviço com chassi v1, outro com chassi v2 e um serviço sem
biblioteca protegido por sidecar. Cada local grava a sua linha de log.
"""

from chassi import CHASSI_V1, CHASSI_V2, com_chassi
from cliente import GeradorSequencial, RelogioSimulado, chamar
from credenciais import CHAVES_API
from elegibilidade import ServidorElegibilidade
from gateway import Gateway
from sidecar import Sidecar

if __name__ == "__main__":
    gerador = GeradorSequencial()
    cabecalho = {"X-Correlation-ID": "req-42"}
    chave = next(iter(CHAVES_API))

    # Dois serviços com a mesma regra, cada um com uma versão do chassi.
    log_v1, log_v2 = [], []
    servico_v1 = ServidorElegibilidade(com_chassi(CHASSI_V1, "elegibilidade", gerador, log_v1)).iniciar()
    servico_v2 = ServidorElegibilidade(com_chassi(CHASSI_V2, "beneficios", gerador, log_v2)).iniciar()
    # Um serviço puro, sem biblioteca, com sidecar ao lado e gateway na borda.
    puro = ServidorElegibilidade().iniciar()
    sidecar = Sidecar(puro.url, gerador).iniciar()
    gateway = Gateway(sidecar.url, RelogioSimulado(1.0), gerador).iniciar()

    chamar(gateway.url, "/hospital/elegibilidades/B-001", {**cabecalho, "apikey": chave})
    chamar(servico_v1.url, "/elegibilidades/B-001", cabecalho)
    chamar(servico_v2.url, "/elegibilidades/B-001", cabecalho)

    print("Mesma requisição, X-Correlation-ID=req-42, uma linha de log por local")
    print("  gateway    ", gateway.registro[0])
    print("  chassi v1  ", log_v1[0])
    print("  chassi v2  ", log_v2[0])
    print("  sidecar    ", sidecar.registro[0])
    print("\nDivergência: o chassi v1 grava `correlation_id` e o v2 grava `correlacao`.")
    print("Uma busca por um dos nomes encontra só metade dos serviços.")

    for servidor in (gateway, sidecar, puro, servico_v1, servico_v2):
        servidor.parar()
