"""Formatos A (nota) e C (lista) de 07/12/2026: todo dia gerado passa na conferência e desenha."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import conteudo_formatos as cf  # noqa: E402
import formatos  # noqa: E402


class TestFormatos(unittest.TestCase):
    def test_conferencia(self):
        for c in cf.gerar():
            self.assertEqual(cf.conferir(c), [], c["dia"])

    def test_c_so_terca_e_sexta(self):
        for c in cf.gerar():
            dow = date.fromisoformat(c["dia"]).weekday()
            self.assertEqual(c["formato"] == "lista", dow in (1, 4), c["dia"])

    def test_desenha(self):
        c = cf.gerar()[0]
        ims = formatos.desenhar_todos(c)
        self.assertEqual(len(ims), len(c["blocos"]))
        self.assertEqual(ims[0].size, (1080, 1350))


if __name__ == "__main__":
    unittest.main()
