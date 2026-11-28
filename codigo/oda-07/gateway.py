"""Gateway: ponto único de entrada na borda, na frente de Elegibilidade.

Faz, nesta ordem: roteia /hospital/elegibilidades/... para Elegibilidade
(removendo /hospital), autentica (cabeçalho `apikey` ou `Authorization: Bearer`),
confere o escopo do JWT, limita 3 chamadas por segundo por consumidor, aplica a
política de correlação e grava uma linha de log. O corpo e o status que vêm de
Elegibilidade são repassados sem interpretação: o gateway não conhece as regras
de negócio, como "plano_vencido". Relógio e gerador de identificador são
injetados para a saída ser igual em cada execução.
"""

import json
import math
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from chassi import CABECALHO, caminho_sem_dado_pessoal, linha_de_log, obter_correlacao
from credenciais import ErroCredencial, consumidor_da_chave, verificar_jwt

PREFIXO = "/hospital"
ESCOPO_EXIGIDO = "elegibilidade:ler"


class Gateway:
    def __init__(self, url_destino, relogio, gerador_id, limite_por_segundo=3):
        self.url_destino = url_destino
        self.relogio = relogio
        self.gerador_id = gerador_id
        self.limite = limite_por_segundo
        self.registro = []       # linhas de log, uma por requisição
        self._contagem = {}      # (consumidor, segundo) -> chamadas já feitas
        self._trava = threading.Lock()
        self._http = None

    @property
    def url(self):
        host, porta = self._http.server_address
        return f"http://{host}:{porta}"

    def iniciar(self):
        gateway = self

        class Tratador(BaseHTTPRequestHandler):
            def do_GET(self):
                status, corpo, cabecalhos = gateway.tratar(self.path, dict(self.headers))
                dados = json.dumps(corpo).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                for nome, valor in cabecalhos.items():
                    self.send_header(nome, valor)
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

    def tratar(self, caminho, cabecalhos):
        correlacao = obter_correlacao(cabecalhos, self.gerador_id)
        status, corpo, extras, consumidor = self._decidir(caminho, cabecalhos, correlacao)
        self.registro.append(linha_de_log({
            "local": "gateway", "correlacao": correlacao, "consumidor": consumidor,
            "caminho": caminho_sem_dado_pessoal(caminho), "status": status}))
        return status, corpo, {**extras, CABECALHO: correlacao}

    def _decidir(self, caminho, cabecalhos, correlacao):
        if not caminho.startswith(PREFIXO + "/elegibilidades/"):
            return 404, {"codigo": "rota_desconhecida"}, {}, None
        try:
            consumidor = self._autenticar({k.lower(): v for k, v in cabecalhos.items()})
        except PermissionError as erro:  # credencial válida, mas sem o escopo
            return 403, {"codigo": str(erro)}, {}, None
        except ErroCredencial as erro:
            return 401, {"codigo": erro.motivo}, {}, None
        espera = self._reservar_cota(consumidor)
        if espera is not None:
            return 429, {"codigo": "limite_excedido"}, {"Retry-After": str(espera)}, consumidor
        status, corpo = self._encaminhar(caminho[len(PREFIXO):], correlacao)
        return status, corpo, {}, consumidor

    def _autenticar(self, cabecalhos):
        if "apikey" in cabecalhos:
            return consumidor_da_chave(cabecalhos["apikey"])
        autorizacao = cabecalhos.get("authorization", "")
        if autorizacao.startswith("Bearer "):
            claims = verificar_jwt(autorizacao[len("Bearer "):], self.relogio)
            if ESCOPO_EXIGIDO not in claims["escopos"]:
                raise PermissionError("escopo_insuficiente")
            return claims["sub"]
        raise ErroCredencial("credencial_ausente")

    def _reservar_cota(self, consumidor):
        """Janela fixa de 1 s por consumidor. Devolve None se passou, ou os segundos de espera."""
        agora = self.relogio()
        segundo = math.floor(agora)
        with self._trava:
            usadas = self._contagem.get((consumidor, segundo), 0)
            if usadas >= self.limite:
                return max(1, math.ceil(segundo + 1 - agora))
            self._contagem[(consumidor, segundo)] = usadas + 1
        return None

    def _encaminhar(self, caminho, correlacao):
        pedido = urllib.request.Request(self.url_destino + caminho, headers={CABECALHO: correlacao})
        try:
            with urllib.request.urlopen(pedido, timeout=5) as resposta:
                return resposta.status, json.load(resposta)
        except urllib.error.HTTPError as erro:
            return erro.code, json.load(erro)
