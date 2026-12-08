"""Portões das figuras de arquitetura em SVG usadas pelas ODAs."""

from pathlib import Path
import runpy
import sys
import unittest

import yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from scripts.gerar_odas import figuras_usadas  # noqa: E402


class TestFiguras(unittest.TestCase):
    def test_svg_publicado_e_o_que_o_roteiro_gera(self):
        for roteiro in sorted(RAIZ.glob("odas/*/figuras/*.py")):
            with self.subTest(roteiro=str(roteiro.relative_to(RAIZ))):
                figura = runpy.run_path(str(roteiro))["f"]
                self.assertEqual(roteiro.with_suffix(".svg").read_text(encoding="utf-8"), figura.svg())

    def test_figuras_citadas_existem_e_sao_acessiveis(self):
        for arquivo in sorted(RAIZ.glob("odas/*/oda.yml")):
            dados = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
            for figura in figuras_usadas(dados):
                with self.subTest(oda=arquivo.parent.name, figura=figura):
                    svg = (arquivo.parent / figura).read_text(encoding="utf-8")
                    self.assertIn('role="img"', svg)
                    self.assertIn('<title id="title">', svg)
                    self.assertIn('<desc id="desc">', svg)


if __name__ == "__main__":
    unittest.main()
