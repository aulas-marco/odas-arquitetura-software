"""Teste opcional: executa de verdade o laboratório Kafka da ODA 10. Roda só com ODA_DOCKER=1."""

import os
from pathlib import Path
import re
import subprocess
import unittest

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "codigo" / "oda-10"


@unittest.skipUnless(os.environ.get("ODA_DOCKER") == "1", "defina ODA_DOCKER=1 para executar com Docker")
@unittest.skipUnless(PASTA.is_dir(), "codigo/oda-10 ainda não existe")
class TestDockerOda10(unittest.TestCase):
    def test_verificar_kafka_imprime_sete_secoes(self):
        subprocess.run(["docker", "compose", "up", "-d", "--wait"], cwd=PASTA, check=True, capture_output=True, timeout=600)
        try:
            r = subprocess.run(["docker", "compose", "run", "--rm", "--build", "-T", "cliente"], cwd=PASTA,
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(len(re.findall(r"^\[\d\] ", r.stdout, flags=re.M)), 7, r.stdout)
            self.assertIn("cobranças de E-302 no banco: 1", r.stdout)
        finally:
            subprocess.run(["docker", "compose", "down"], cwd=PASTA, capture_output=True, timeout=300)


if __name__ == "__main__":
    unittest.main()
