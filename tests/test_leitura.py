import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from leitura.core import (DEMO_CSV, carregar_csv, demo, estatisticas,
                          estimativa, grafico_svg, meta)
from leitura.server import make_server


class TestNucleo(unittest.TestCase):
    def setUp(self):
        self.livros = carregar_csv(DEMO_CSV)
        self.est = estatisticas(self.livros)

    def test_demo_biblioteca(self):
        self.assertEqual(self.est["total"], 12)
        self.assertEqual(self.est["lidos"], 7)
        self.assertEqual(self.est["lendo"], 1)
        self.assertEqual(self.est["na_fila"], 4)

    def test_paginas_e_notas(self):
        self.assertEqual(self.est["paginas_lidas"], 1798)
        self.assertEqual(self.est["paginas_restantes"], 1812)
        self.assertEqual(self.est["nota_media"], 4.29)
        self.assertEqual(self.est["resenhas"], 5)
        self.assertEqual(self.est["autor_mais_presente"], "Machado de Assis")

    def test_progresso_e_proximo(self):
        andamento = self.est["em_andamento"][0]
        self.assertEqual(andamento["titulo"], "Grande Sertão: Veredas")
        self.assertEqual(andamento["progresso"], 35.2)
        self.assertEqual(self.est["proximo_da_fila"]["titulo"],
                         "Cem Anos de Solidão")

    def test_meta(self):
        m = meta(24, 7, 180, 1812)
        self.assertEqual(m["faltam_livros"], 17)
        self.assertEqual(m["livros_por_mes"], 2.83)
        self.assertEqual(m["paginas_por_dia"], 10.07)
        self.assertTrue(meta(10, 10, 30)["meta_cumprida"])

    def test_estimativa(self):
        e = estimativa(448, 30, 30)
        self.assertEqual(e["horas_totais"], 14.93)
        self.assertEqual(e["dias"], 29.9)

    def test_csv_invalido(self):
        with self.assertRaises(ValueError):
            carregar_csv("titulo;autor\nX;Y\n")
        with self.assertRaises(ValueError):
            carregar_csv(DEMO_CSV.replace(";lido;", ";voando;", 1))

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(demo(), demo())
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("1584 pág.", svg)
        self.assertIn("ARA 535", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = make_server(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health_e_ui(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["agente"], "ara535")
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("lombada", html)
        self.assertIn("Grande Sertão", html)

    def test_biblioteca_e_meta_post(self):
        _, corpo = self._get("/api/biblioteca")
        self.assertEqual(json.loads(corpo)["estatisticas"]["lidos"], 7)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/meta",
            data=json.dumps({"alvo": 24, "lidos": 7, "dias": 180,
                             "paginas_restantes": 1812}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["faltam_livros"], 17)


if __name__ == "__main__":
    unittest.main()
