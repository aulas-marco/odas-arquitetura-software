"""Serviço de Elegibilidade: decide se um beneficiário pode usar o plano.

Roda como servidor HTTP de verdade numa porta livre. A regra "plano vencido não
é elegível" mora só aqui. Quem está na frente do serviço (gateway ou sidecar)
nunca precisa conhecê-la. O serviço aceita, opcionalmente, um decorador de
biblioteca (o chassi) que acrescenta correlação e log sem mudar a regra.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_BANCO = {  # dados sintéticos, acessíveis só a este serviço
    "B-001": {"beneficiario_id": "B-001", "elegivel": True},
    "B-002": {"beneficiario_id": "B-002", "elegivel": False, "motivo": "plano_vencido"},
}


class ServidorElegibilidade:
    def __init__(self, decorador=None):
        self.chamadas = 0
        self._http = None
        # O decorador do chassi envolve o tratamento; sem ele o serviço roda puro.
        self.atender = decorador(self._atender) if decorador else self._atender

    @property
    def url(self):
        host, porta = self._http.server_address
        return f"http://{host}:{porta}"

    def iniciar(self):
        servidor = self

        class Tratador(BaseHTTPRequestHandler):
            def do_GET(self):
                servidor.chamadas += 1
                status, corpo, cabecalhos = servidor.atender(self.path, dict(self.headers))
                dados = json.dumps(corpo).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                for nome, valor in cabecalhos.items():
                    self.send_header(nome, valor)
                self.end_headers()
                self.wfile.write(dados)

            def log_message(self, *args):  # silencia o log de acesso no terminal
                pass

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Tratador)
        self._http.daemon_threads = True
        threading.Thread(target=self._http.serve_forever, daemon=True).start()
        return self

    def parar(self):
        self._http.shutdown()
        self._http.server_close()

    def _atender(self, caminho, cabecalhos):
        """Responde GET /elegibilidades/{beneficiario_id}: (status, corpo, cabeçalhos)."""
        beneficiario_id = caminho.rsplit("/", 1)[-1]
        registro = _BANCO.get(beneficiario_id)
        if registro is None:
            return 404, {"codigo": "beneficiario_nao_encontrado"}, {}
        return 200, registro, {}
