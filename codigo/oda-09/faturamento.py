"""Consumidores de Faturamento: um ingênuo e um idempotente.

Os dois recebem ResultadoLaboratorialDisponibilizado.v1 e registram a cobrança
administrativa do exame num banco SQLite em memória. O ingênuo cobra a cada
entrega. O idempotente grava o event_id em processed_events e a cobrança em
billing_effects na mesma transação: se o event_id já existe, a entrega
repetida é reconhecida e não gera uma segunda cobrança.
"""

import sqlite3

ESQUEMA = """
CREATE TABLE billing_effects (exam_id TEXT, valor_centavos INTEGER);
CREATE TABLE processed_events (event_id TEXT PRIMARY KEY);
"""
VALOR_CENTAVOS = 4500


class FaturamentoIngenuo:
    def __init__(self):
        self.banco = sqlite3.connect(":memory:")
        self.banco.executescript(ESQUEMA)

    def processar(self, evento):
        with self.banco:
            self.banco.execute("INSERT INTO billing_effects VALUES (?, ?)", (evento["exam_id"], VALOR_CENTAVOS))
        return "cobrança registrada"

    def cobrancas(self, exame):
        return self.banco.execute("SELECT COUNT(*) FROM billing_effects WHERE exam_id = ?", (exame,)).fetchone()[0]


class FaturamentoIdempotente(FaturamentoIngenuo):
    def processar(self, evento):
        try:
            with self.banco:  # uma transação: as duas linhas entram juntas ou nenhuma entra
                self.banco.execute("INSERT INTO processed_events VALUES (?)", (evento["event_id"],))
                self.banco.execute("INSERT INTO billing_effects VALUES (?, ?)", (evento["exam_id"], VALOR_CENTAVOS))
        except sqlite3.IntegrityError:
            return "duplicata reconhecida, nenhuma cobrança nova"
        return "cobrança registrada"
