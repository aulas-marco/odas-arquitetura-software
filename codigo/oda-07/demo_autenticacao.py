"""Mostra a autenticação na borda: o gateway recusa antes de chegar a Elegibilidade.

Sete cenários: sem credencial, chave inválida, chaves válidas, JWT expirado, JWT
sem o escopo exigido e JWT válido. Para B-002 o gateway repassa o motivo
"plano_vencido" sem entendê-lo: a regra continua em Elegibilidade.
"""

from cliente import GeradorSequencial, RelogioSimulado, chamar
from credenciais import CHAVES_API, emitir_jwt
from elegibilidade import ServidorElegibilidade
from gateway import Gateway

if __name__ == "__main__":
    relogio = RelogioSimulado(1000.0)
    elegibilidade = ServidorElegibilidade().iniciar()
    gateway = Gateway(elegibilidade.url, relogio, GeradorSequencial()).iniciar()
    chave = next(iter(CHAVES_API))

    cenarios = [
        ("sem credencial", "B-001", {}),
        ("apikey inválida", "B-001", {"apikey": "chave-errada"}),
        ("apikey válida, B-001", "B-001", {"apikey": chave}),
        ("apikey válida, B-002", "B-002", {"apikey": chave}),
        ("JWT expirado", "B-001",
         {"Authorization": "Bearer " + emitir_jwt("app-web", ["elegibilidade:ler"], exp=900)}),
        ("JWT sem escopo", "B-001",
         {"Authorization": "Bearer " + emitir_jwt("app-web", ["exames:ler"], exp=1900)}),
        ("JWT válido", "B-001",
         {"Authorization": "Bearer " + emitir_jwt("app-web", ["elegibilidade:ler"], exp=1900)}),
    ]

    print("GET /hospital/elegibilidades/{id} pelo gateway")
    for rotulo, beneficiario, cabecalhos in cenarios:
        status, corpo, resposta = chamar(gateway.url, f"/hospital/elegibilidades/{beneficiario}", cabecalhos)
        motivo = corpo.get("motivo") or corpo.get("codigo") or ("elegível" if corpo["elegivel"] else "")
        print(f"  {rotulo:<22} -> {status} {motivo:<20} X-Correlation-ID={resposta['X-Correlation-ID']}")

    print(f"\nchamadas que chegaram a Elegibilidade: {elegibilidade.chamadas} de {len(cenarios)}")
    gateway.parar()
    elegibilidade.parar()
