"""Teste opcional: executa de verdade o programa Docker da ODA 08. Roda só com ODA_DOCKER=1."""

import os
from pathlib import Path
import re
import subprocess
import sys
import time
import unittest

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "codigo" / "oda-08"


@unittest.skipUnless(os.environ.get("ODA_DOCKER") == "1", "defina ODA_DOCKER=1 para executar com Docker")
@unittest.skipUnless(PASTA.is_dir(), "codigo/oda-08 ainda não existe")
class TestDockerOda08(unittest.TestCase):
    def test_verificar_borda_imprime_secoes_numeradas(self):
        subprocess.run(["docker", "compose", "up", "-d", "--build"], cwd=PASTA, check=True, capture_output=True, timeout=600)
        try:
            for _ in range(6):
                r = subprocess.run([sys.executable, "-B", "verificar_borda.py"], cwd=PASTA, capture_output=True, text=True, timeout=300)
                if r.returncode == 0:
                    break
                time.sleep(10)
            self.assertEqual(r.returncode, 0, r.stderr)
            secoes = re.findall(r"^\s*\d+[.)]\s+\S", r.stdout, flags=re.M)
            self.assertGreaterEqual(len(secoes), 2, r.stdout)
        finally:
            subprocess.run(["docker", "compose", "down"], cwd=PASTA, capture_output=True, timeout=300)

if __name__ == "__main__":
    unittest.main()
