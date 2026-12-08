"""ODA 13: atualização bloqueada e volta à revisão saudável."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from figuras_svg import Figura  # noqa: E402

f = Figura(1400, 520, "Atualização bloqueada e volta à revisão saudável",
           "A revisão 1 tem dois Pods com a imagem hospital-api:1.0.0 atendendo. O comando kubectl set image troca a imagem "
           "por uma tag inexistente e produz dois efeitos ao mesmo tempo. O Pod novo fica em ImagePullBackOff porque o download "
           "da imagem falha. Por isso o rollout status esgota o tempo, enquanto maxUnavailable igual a 0 mantém os dois "
           "Pods antigos no ar. O comando kubectl rollout undo devolve o Deployment à revisão 1 sem que o serviço tenha caído.")

W, H = 290, 100
f.cartao(40, 190, W, H, "verde", "cubo", "Revisão 1", ["2 Pods com", "hospital-api:1.0.0"])
f.cartao(390, 190, W, H, "azulesc", "codigo", "kubectl set image", ["tag inexistente"])
f.cartao(750, 70, W, H, "cinza", "cubo", "Pod novo", ["ImagePullBackOff"], mono=True)
f.cartao(750, 310, W, H, "verde", "cubo", "maxUnavailable: 0", ["mantém os 2 Pods antigos"])
f.cartao(1080, 70, W, H, "roxo", "monitor", "rollout status", ["esgota o tempo"])
f.cartao(1080, 310, W, H, "azulesc", "ciclo", "rollout undo", ["volta à revisão anterior"])
f.seta(334, 240, 386, 240)
f.seta(684, 225, 746, 125)
f.seta(684, 255, 746, 355)
f.seta(1044, 120, 1076, 120)
f.seta(1225, 174, 1225, 306)
f.caminho("M1225 414 L1225 480 L185 480 L185 294", cor="#1E9C8A")
f.texto(705, 470, "o serviço volta à revisão 1 sem ter caído", "r", "middle", cor="verde")

if __name__ == "__main__":
    f.salvar(__file__)
