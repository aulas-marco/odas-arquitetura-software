"""Apoio das demonstrações: cliente HTTP mínimo, relógio simulado e gerador de identificadores fixos."""

import json
import urllib.error
import urllib.request


def chamar(url, caminho, cabecalhos=None):
    """Devolve (status, corpo em dicionário, cabeçalhos da resposta)."""
    pedido = urllib.request.Request(url + caminho, headers=cabecalhos or {})
    try:
        with urllib.request.urlopen(pedido, timeout=5) as resposta:
            return resposta.status, json.load(resposta), resposta.headers
    except urllib.error.HTTPError as erro:  # 401, 403, 404 e 429 também trazem corpo
        return erro.code, json.load(erro), erro.headers


class RelogioSimulado:
    """Relógio que só anda quando a demonstração manda, para o resultado ser sempre igual."""

    def __init__(self, agora):
        self.agora = agora

    def __call__(self):
        return self.agora


class GeradorSequencial:
    """Gera corr-001, corr-002... no lugar de identificadores aleatórios."""

    def __init__(self):
        self.proximo = 1

    def __call__(self):
        identificador = f"corr-{self.proximo:03d}"
        self.proximo += 1
        return identificador
