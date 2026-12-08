"""Topologia da ODA 11: o que os programas montam e onde cada chamada termina."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1500, 660, "Topologia da ODA 11",
           "Tudo roda num único processo Python no computador do aluno. À esquerda ficam os programas alo_mundo.py, "
           "demo_estado_externo.py e demo_configuracao.py, que chamam a biblioteca boto3. O arquivo ambiente.py configura o boto3 "
           "com credenciais falsas e com a região. O Moto, ativado por mock_aws, intercepta as chamadas do boto3 e responde em memória "
           "como quatro serviços da AWS. São eles o bucket hospital-laudos do S3, a tabela hospital-elegibilidade do DynamoDB, "
           "os parâmetros de elegibilidade do Parameter Store e o segredo da operadora no Secrets Manager. O estado simulado "
           "é apagado quando o programa termina. A AWS real aparece fora do processo, separada por uma linha vermelha tracejada que indica que "
           "nenhuma chamada sai da máquina.")

f.fronteira(20, 20, 1210, 620, "azul", "Seu computador · um processo Python", fundo="#FBFCFE")
programas = [("alo_mundo.py", "laudo no S3"), ("demo_estado_externo.py", "réplicas e tabela"),
             ("demo_configuracao.py", "parâmetros e segredo")]
for i, (nome, uso) in enumerate(programas):
    y = 80 + i * 118
    f.cartao(50, y, 350, 92, "violeta", "codigo", nome, [uso])
    f.seta(404, y + 46, 466, 316)
f.cartao(50, 470, 350, 92, "cinza", "chave", "ambiente.py", ["credenciais falsas e região"])
f.seta(404, 516, 466, 346, "configura", 444, 450, "start", tracejada=True)

f.cartao(470, 262, 230, 112, "azul", "engrenagem", "boto3", ["mesmas chamadas", "da AWS"])
f.seta(704, 318, 756, 318, "intercepta", 730, 352)

f.fronteira(760, 70, 450, 540, "verde", "Moto · mock_aws, estado em memória", fundo="#F3FBF9")
servicos = [("roxo", "bucket", "S3", "hospital-laudos"), ("verde", "banco", "DynamoDB", "hospital-elegibilidade"),
            ("ciano", "engrenagem", "Parameter Store", "/hospital/<amb>/elegibilidade"),
            ("violeta", "chave", "Secrets Manager", "hospital/<amb>/operadora")]
for i, (cor, icone, nome, recurso) in enumerate(servicos):
    f.cartao(785, 115 + i * 112, 400, 92, cor, icone, nome, [recurso], mono=True)
f.texto(985, 596, "apagado quando o programa termina", "r", "middle")

f.cartao(1270, 262, 220, 112, "cinza", "nuvem", "AWS real", ["não usada", "nesta ODA"])
f.caminho("M1214 318 L1264 318", tracejada=True, cor="#B3261E")
f.texto(1240, 306, "✕", "t", "middle", cor="vermelho")
f.texto(1380, 410, "nenhuma chamada", "r", "middle", cor="vermelho")
f.texto(1380, 428, "sai da máquina", "r", "middle", cor="vermelho")

if __name__ == "__main__":
    f.salvar(__file__)
