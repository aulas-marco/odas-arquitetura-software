"""Serviço de Elegibilidade da ODA 08: dados em memória e spans OpenTelemetry."""

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from opentelemetry import propagate, trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

INSTANCIA = os.getenv("INSTANCIA", "a")

# Dados em memória: não há banco nesta ODA.
BENEFICIARIOS = {
    "B-001": {"elegivel": True},
    "B-002": {"elegivel": False, "motivo": "plano_vencido"},
}

# Estado da demonstração: quando verdadeiro, a instância responde 500.
estado = {"falhando": False}

app = FastAPI(title="Elegibilidade", version="1.0.0")

provider = TracerProvider(resource=Resource.create({SERVICE_NAME: "elegibilidade"}))
provider.add_span_processor(
    BatchSpanProcessor(
        OTLPSpanExporter(endpoint=os.environ["OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"])
    )
)
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("elegibilidade")


@app.middleware("http")
async def rastrear(request: Request, call_next):
    contexto = propagate.extract(dict(request.headers))
    with tracer.start_as_current_span("HTTP request", context=contexto) as span:
        span.set_attribute("servico.instancia", INSTANCIA)
        correlation_id = request.headers.get("X-Correlation-ID")
        if correlation_id:
            span.set_attribute("correlation.id", correlation_id)
        response = await call_next(request)
        rota = getattr(request.scope.get("route"), "path", "/rota-desconhecida")
        span.update_name(f"{request.method} {rota}")
        span.set_attribute("http.response.status_code", response.status_code)
    response.headers["X-Instancia"] = INSTANCIA
    return response


@app.get("/health")
def health():
    return {"status": "ok", "instancia": INSTANCIA}


@app.post("/falhar")
def falhar():
    """Rota administrativa só para a demonstração."""
    estado["falhando"] = True
    return {"falhando": True, "instancia": INSTANCIA}


@app.get("/elegibilidades/{beneficiario_id}")
def consultar(beneficiario_id: str):
    if estado["falhando"]:
        return JSONResponse({"codigo": "falha_simulada"}, status_code=500)
    dados = BENEFICIARIOS.get(beneficiario_id)
    if dados is None:
        return JSONResponse({"codigo": "beneficiario_nao_encontrado"}, status_code=404)
    return {"beneficiario_id": beneficiario_id, **dados}
