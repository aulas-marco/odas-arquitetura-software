"""Chassi: biblioteca que um serviço importa para ganhar correlação e log estruturado.

A política tem duas partes. Correlação: se a requisição traz X-Correlation-ID, o
valor é preservado, senão um novo é gerado. Log: uma linha JSON por requisição,
sem dado de paciente (o identificador do beneficiário no caminho é omitido).

Existem duas versões do chassi. Na v2 o campo `correlation_id` foi renomeado
para `correlacao` e surgiu `versao_chassi`. Como cada serviço atualiza a
biblioteca no seu próprio ritmo, dois serviços podem gravar logs diferentes.
"""

import json

CABECALHO = "X-Correlation-ID"
CHASSI_V1 = "v1"
CHASSI_V2 = "v2"


def obter_correlacao(cabecalhos, gerador):
    """Política de correlação compartilhada por gateway, chassi e sidecar."""
    for nome, valor in cabecalhos.items():
        if nome.lower() == CABECALHO.lower() and valor:
            return valor
    return gerador()


def caminho_sem_dado_pessoal(caminho):
    """/elegibilidades/B-001 vira /elegibilidades/{id}: o log não guarda o beneficiário."""
    partes = caminho.rstrip("/").split("/")
    return "/".join(partes[:-1] + ["{id}"])


def linha_de_log(campos):
    return json.dumps(campos, ensure_ascii=False)


def com_chassi(versao, servico, gerador, registro):
    """Decorador do tratamento de requisição: tratar(caminho, cabecalhos) -> (status, corpo, cabeçalhos)."""

    def decorador(tratar):
        def envolvido(caminho, cabecalhos):
            correlacao = obter_correlacao(cabecalhos, gerador)
            status, corpo, saida = tratar(caminho, {**cabecalhos, CABECALHO: correlacao})
            base = {"servico": servico, "caminho": caminho_sem_dado_pessoal(caminho), "status": status}
            if versao == CHASSI_V1:
                campos = {**base, "correlation_id": correlacao}
            else:
                campos = {**base, "correlacao": correlacao, "versao_chassi": CHASSI_V2}
            registro.append(linha_de_log(campos))
            return status, corpo, {**saida, CABECALHO: correlacao}
        return envolvido
    return decorador
