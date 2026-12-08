"""ODA 11: quem opera cada parte do laudo no S3."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1420, 470, "Quem opera cada parte do laudo no S3",
           "Resultados chama a API do S3 para guardar o laudo no bucket hospital-laudos. O bucket fica dentro da fronteira "
           "operada pelo provedor, que responde pelo disco, pela réplica e pela durabilidade. A equipe fica fora dessa fronteira "
           "e configura o bloqueio de acesso público e o prazo do link. O bucket gera um link temporário para um único objeto, "
           "válido por 300 segundos, que o paciente abre pelo portal sem receber acesso ao bucket.")

f.cartao(40, 70, 290, 96, "violeta", "documento", "Resultados", ["chama a API do S3"])
f.cartao(40, 300, 290, 96, "roxo", "chave", "Equipe", ["bloqueio de acesso público", "prazo do link"])
f.fronteira(430, 40, 400, 390, "verde", "Operado pelo provedor", fundo="#F3FBF9")
f.cartao(460, 180, 340, 110, "roxo", "bucket", "Bucket S3", ["hospital-laudos", "disco, réplica, durabilidade"])
f.cartao(890, 180, 270, 110, "ciano", "documento", "Link temporário", ["um objeto só", "válido por 300 s"])
f.cartao(1210, 180, 180, 110, "azul", "monitor", "Paciente", ["portal"])
f.seta(334, 118, 456, 215)
f.texto(346, 132, "guarda", "r")
f.seta(334, 348, 456, 262)
f.texto(346, 362, "configura", "r")
f.seta(804, 235, 886, 235)
f.texto(860, 222, "gera", "r", "middle")
f.seta(1164, 235, 1206, 235)

if __name__ == "__main__":
    f.salvar(__file__)
