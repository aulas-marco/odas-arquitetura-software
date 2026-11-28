"""Credenciais aceitas pelo gateway: chaves de API (API keys) e tokens JWT.

A chave de API é uma senha longa que identifica um consumidor. O JWT (JSON Web
Token) é um texto com três partes separadas por ponto: cabeçalho, conteúdo e
assinatura. A assinatura HS256 usa um segredo que só o emissor e o verificador
conhecem, então qualquer alteração no conteúdo invalida o token. Tudo aqui usa
apenas a biblioteca padrão. O relógio é passado como função para que a
expiração seja igual em cada execução.
"""

import base64
import hashlib
import hmac
import json

# Tabela de chaves de API: chave -> consumidor (dados sintéticos).
CHAVES_API = {
    "chave-portal-parceiro-9f2c": "portal-parceiro",
    "chave-atendimento-presencial-41ab": "atendimento-presencial",
}

SEGREDO_JWT = b"segredo-didatico-da-oda-07"


class ErroCredencial(Exception):
    """Credencial recusada. O atributo motivo diz por quê, em poucas palavras."""

    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


def consumidor_da_chave(chave):
    consumidor = CHAVES_API.get(chave)
    if consumidor is None:
        raise ErroCredencial("apikey_invalida")
    return consumidor


def _b64(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


def _desb64(texto):
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def _assinar(conteudo, segredo):
    return _b64(hmac.new(segredo, conteudo.encode(), hashlib.sha256).digest())


def emitir_jwt(sub, escopos, exp, segredo=SEGREDO_JWT):
    """Gera um JWT. sub é o dono, escopos é a lista de permissões, exp é o instante de validade."""
    cabecalho = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    corpo = _b64(json.dumps({"sub": sub, "escopos": escopos, "exp": exp}).encode())
    conteudo = f"{cabecalho}.{corpo}"
    return f"{conteudo}.{_assinar(conteudo, segredo)}"


def verificar_jwt(token, relogio, segredo=SEGREDO_JWT):
    """Devolve os claims (campos do token) ou levanta ErroCredencial."""
    try:
        cabecalho, corpo, assinatura = token.split(".")
        claims = json.loads(_desb64(corpo))
    except (ValueError, UnicodeDecodeError):
        raise ErroCredencial("jwt_malformado")
    esperada = _assinar(f"{cabecalho}.{corpo}", segredo)
    if not hmac.compare_digest(assinatura, esperada):
        raise ErroCredencial("assinatura_invalida")
    if claims["exp"] <= relogio():
        raise ErroCredencial("jwt_expirado")
    return claims
