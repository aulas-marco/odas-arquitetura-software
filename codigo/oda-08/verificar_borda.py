"""Verifica as políticas da borda da ODA 08 (somente biblioteca padrão)."""

import json
import secrets
import time
import urllib.error
import urllib.request

KONG = "http://localhost:18000/hospital/elegibilidades/"
FALHAR_B = "http://localhost:18102/falhar"
JAEGER = "http://localhost:16686/api/traces/"
PORTAL = "chave-portal-parceiro"
PRESENCIAL = "chave-atendimento-presencial"


def chamar(beneficiario="B-001", chave=None, extra=None):
    cabecalhos = dict(extra or {})
    if chave:
        cabecalhos["apikey"] = chave
    req = urllib.request.Request(KONG + beneficiario, headers=cabecalhos)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.headers, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        corpo = e.read()
        try:
            corpo = json.loads(corpo)
        except ValueError:
            corpo = {}
        return e.code, e.headers, corpo


def aguardar_borda():
    """Espera o Kong responder (401 sem chave) antes de começar, por até 30 s."""
    limite = time.time() + 30
    while time.time() < limite:
        try:
            chamar()
            return
        except OSError:
            time.sleep(1)
    raise SystemExit("Kong não respondeu em 30 s; confira docker compose ps")


def secao(numero, titulo):
    print(f"\n[{numero}] {titulo}")
    time.sleep(1.1)  # deixa a cota por segundo zerar


aguardar_borda()
secao(1, "Sem chave")
status, _, _ = chamar()
print(f"  status {status} (esperado 401)")

secao(2, "Chave válida, B-001")
status, h, corpo = chamar(chave=PORTAL, extra={"X-Correlation-ID": "ODA08-CORR-001"})
print(f"  status {status}, elegivel={corpo.get('elegivel')}")
print(f"  X-Correlation-ID ecoado: {h.get('X-Correlation-ID')}")
print(f"  X-Instancia presente: {h.get('X-Instancia') in ('a', 'b')}")

secao(3, "B-002, plano vencido")
status, _, corpo = chamar("B-002", chave=PORTAL)
print(f"  status {status}, elegivel={corpo.get('elegivel')}, motivo={corpo.get('motivo')}")

secao(4, "Cota de 3 por segundo por consumidor")
respostas = [chamar(chave=PORTAL) for _ in range(6)]
codigos = [r[0] for r in respostas]
print(f"  portal-parceiro, 6 chamadas: {codigos.count(200)} com 200, {codigos.count(429)} com 429")
limitada = next(r for r in respostas if r[0] == 429)
print(f"  429 traz Retry-After={limitada[1].get('Retry-After')}, "
      f"X-RateLimit-Limit-Second={limitada[1].get('X-RateLimit-Limit-Second')}")
status, _, _ = chamar(chave=PRESENCIAL)
print(f"  atendimento-presencial em seguida: status {status} (cota separada)")

secao(5, "Balanceamento round-robin")
instancias = set()
for _ in range(6):
    _, h, _ = chamar(chave=PORTAL)
    instancias.add(h.get("X-Instancia"))
    time.sleep(0.45)
print(f"  instâncias que responderam: {sorted(instancias)}")

secao(6, "Healthcheck passivo com a instância b falhando")
urllib.request.urlopen(urllib.request.Request(FALHAR_B, method="POST"), timeout=10).read()
falhas = 0
for _ in range(20):
    status, h, _ = chamar(chave=PORTAL)
    if status == 500:
        falhas += 1
    time.sleep(0.45)
    if falhas and status == 200 and h.get("X-Instancia") == "a" and falhas >= 3:
        break
finais = []
for _ in range(6):
    status, h, _ = chamar(chave=PORTAL)
    finais.append((status, h.get("X-Instancia") or "-"))
    time.sleep(0.45)
print(f"  respostas 500 recebidas até a retirada: {falhas}")
print(f"  6 chamadas seguintes: status {sorted({s for s, _ in finais})}, "
      f"instâncias {sorted({i for _, i in finais})}")

secao(7, "Rastro distribuído no Jaeger")
trace_id = secrets.token_hex(16)
traceparent = f"00-{trace_id}-{secrets.token_hex(8)}-01"
status, _, _ = chamar(chave=PORTAL, extra={"traceparent": traceparent})
print(f"  chamada com traceparent: status {status}")
spans = set()
limite = time.time() + 15
while time.time() < limite:
    try:
        with urllib.request.urlopen(JAEGER + trace_id, timeout=5) as r:
            dados = json.loads(r.read())["data"][0]
        spans = {(dados["processes"][s["processID"]]["serviceName"], s["operationName"])
                 for s in dados["spans"]}
        if {"kong-gateway", "elegibilidade"} <= {srv for srv, _ in spans}:
            break
    except (urllib.error.URLError, KeyError, IndexError):
        pass
    time.sleep(1)
for servico, operacao in sorted(spans):
    print(f"  {servico}: {operacao}")
if not spans:
    print("  nenhum span encontrado em 15 s")
