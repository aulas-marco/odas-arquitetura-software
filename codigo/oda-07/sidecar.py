"""Sidecar: proxy local, em porta própria, posto ao lado de Elegibilidade.

Recebe as chamadas destinadas ao serviço, aplica a mesma política de correlação
e de log do chassi e repassa tudo ao serviço, cujo código não muda. Serve a
serviços que não podem importar a biblioteca (outra linguagem, sistema legado).
"""

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from chassi import CABECALHO, caminho_sem_dado_pessoal, linha_de_log, obter_correlacao


class Sidecar:
    def __init__(self, url_servico, gerador_id):
        self.url_servico = url_servico
        self.gerador_id = gerador_id
        self.registro = []
        self._http = None

    @property
    def url(self):
        host, porta = self._http.server_address
        return f"http://{host}:{porta}"

    def iniciar(self):
        sidecar = self

        class Tratador(BaseHTTPRequestHandler):
            def do_GET(self):
                status, corpo, correlacao = sidecar.repassar(self.path, dict(self.headers))
                dados = json.dumps(corpo).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                self.send_header(CABECALHO, correlacao)
                self.end_headers()
                self.wfile.write(dados)

            def log_message(self, *args):
                pass

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Tratador)
        self._http.daemon_threads = True
        threading.Thread(target=self._http.serve_forever, daemon=True).start()
        return self

    def parar(self):
        self._http.shutdown()
        self._http.server_close()

    def repassar(self, caminho, cabecalhos):
        correlacao = obter_correlacao(cabecalhos, self.gerador_id)
        pedido = urllib.request.Request(self.url_servico + caminho, headers={CABECALHO: correlacao})
        try:
            with urllib.request.urlopen(pedido, timeout=5) as resposta:
                status, corpo = resposta.status, json.load(resposta)
        except urllib.error.HTTPError as erro:
            status, corpo = erro.code, json.load(erro)
        self.registro.append(linha_de_log({
            "local": "sidecar", "correlacao": correlacao,
            "caminho": caminho_sem_dado_pessoal(caminho), "status": status}))
        return status, corpo, correlacao
