import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import demo  # noqa: E402
import vigia  # noqa: E402


class Demo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        p = Path(cls.tmp.name)
        demo.gerar(p)
        vigia.main(["rodar", "--video", str(p / "cena.mp4"), "--regras", str(p / "regras.yaml"),
                    "--saida", str(p / "saida"), "--marcado"])
        with open(p / "saida/eventos.csv", encoding="utf-8") as f:
            cls.ev = list(csv.DictReader(f))
        cls.resumo = json.loads((p / "saida/resumo.json").read_text())
        cls.saida = p / "saida"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def tempos(self, regra):
        return [float(e["tempo"]) for e in self.ev if e["regra"] == regra]

    def test_linha_conta_uma_vez(self):
        self.assertEqual(len(self.tempos("portao")), 1)
        self.assertTrue(1 < self.tempos("portao")[0] < 3)

    def test_movimento_so_quando_ha_alguem(self):
        t = [x for x in self.tempos("area-restrita") if x < 10]
        self.assertTrue(t and all(3 <= x < 8.2 for x in t), t)

    def test_permanencia_depois_de_3s(self):
        t = [x for x in self.tempos("parado-na-area") if x < 10]
        self.assertEqual(len(t), 1, t)
        self.assertTrue(6 <= t[0] < 7.5, t)

    def test_nivel(self):
        t = self.tempos("tanque-cheio")
        self.assertEqual(len(t), 1, t)
        self.assertTrue(8 <= t[0] <= 10, t)

    def test_camera_tampada(self):
        t = self.tempos("camera-tampada")
        self.assertEqual(len(t), 1, t)
        self.assertTrue(10.9 <= t[0] <= 11.5, t)

    def test_arquivos(self):
        self.assertEqual(self.resumo["eventos"], len(self.ev))
        for nome in ("relatorio.html", "marcado.mp4"):
            self.assertGreater((self.saida / nome).stat().st_size, 0)


class Regras(unittest.TestCase):
    def erro(self, texto):
        with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
            f.write(texto)
            f.flush()
            with self.assertRaises(vigia.ErroRegra) as c:
                vigia.carregar_regras(f.name)
        return str(c.exception)

    def test_recusa_regra_ruim(self):
        self.assertIn("nenhuma regra", self.erro("regras: []"))
        self.assertIn("desconhecido", self.erro("regras: [{nome: a, tipo: rosto}]"))
        self.assertIn("falta", self.erro("regras: [{nome: a, tipo: linha}]"))
        self.assertIn("repetido", self.erro("regras: [{nome: a, tipo: tampada}, {nome: a, tipo: tampada}]"))

    def test_cruzamento(self):
        self.assertNotEqual(vigia.cruzou((0, 0), (0, 10), (-5, 5), (5, 5)), 0)
        self.assertEqual(vigia.cruzou((0, 0), (0, 10), (-5, 20), (5, 20)), 0)


if __name__ == "__main__":
    unittest.main()
