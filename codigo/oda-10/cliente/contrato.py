"""Contrato do evento ResultadoLaboratorialDisponibilizado.v1, publicado por Resultados.

O contrato tem cinco campos obrigatórios e recusa campos desconhecidos. Os
identificadores são sintéticos e o resultado clínico não viaja no evento: o
campo result_reference aponta para o recurso que Resultados controla.
"""

NOME = "ResultadoLaboratorialDisponibilizado.v1"
CAMPOS = ("event_id", "occurred_at", "exam_id", "patient_id", "result_reference")


class ContratoInvalido(ValueError):
    pass


def validar(evento):
    faltando = [c for c in CAMPOS if c not in evento]
    desconhecidos = sorted(set(evento) - set(CAMPOS))
    if faltando:
        raise ContratoInvalido(f"campo obrigatório ausente: {', '.join(faltando)}")
    if desconhecidos:
        raise ContratoInvalido(f"campo desconhecido: {', '.join(desconhecidos)}")
    return evento


def novo_evento(numero, exame, paciente):
    return {
        "event_id": f"evt-{numero:03d}",
        "occurred_at": f"2026-12-07T19:{numero:02d}:00-03:00",
        "exam_id": exame,
        "patient_id": paciente,
        "result_reference": f"/resultados/{exame}",
    }
