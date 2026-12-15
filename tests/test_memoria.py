"""Testes isolados da memória local."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import memoria


class TestMemoria(unittest.TestCase):
    def setUp(self):
        """Usa uma pasta temporária para preservar as preferências reais."""
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.ficheiro = Path(pasta.name) / "memoria.json"
        substituicao = patch.object(memoria, "FICHEIRO", self.ficheiro)
        substituicao.start()
        self.addCleanup(substituicao.stop)

    def test_guardar_e_substituir(self):
        """Recupera apenas as opções seguras da última pesquisa guardada."""
        pedido = {
            "fonte": "ITJobs API", "areas": ["Backend"], "competencias": ["C#"],
            "filtros": {"nivel": "Júnior", "modalidade": "Remoto",
                        "localizacao": "privado"},
            "api_key": "privado", "extras": "privado", "descricao": "privado"
        }
        memoria.guardar_preferencias(pedido)
        self.assertNotIn("privado", self.ficheiro.read_text(encoding="utf-8"))
        dados = memoria.carregar_preferencias()
        self.assertEqual(dados["areas"], ["Backend"])
        self.assertEqual(dados["competencias"], ["C#"])
        self.assertEqual(dados["filtros"], {"nivel": "Júnior", "modalidade": "Remoto"})
        memoria.guardar_preferencias({"fonte": "Dados sintéticos"})
        self.assertEqual(memoria.carregar_preferencias()["areas"], [])

    def test_inexistente_ou_invalida(self):
        """Tolera JSON vazio, corrompido, mal codificado ou com opções inválidas."""
        self.assertIsNone(memoria.carregar_preferencias())
        for conteudo in (b"", b"{", b"[]", b"\xff", b'{"fonte":"desconhecida"}',
                         b'{"fonte":"ITJobs API","areas":["privado"]}'):
            with self.subTest(conteudo=conteudo):
                self.ficheiro.write_bytes(conteudo)
                self.assertIsNone(memoria.carregar_preferencias())

    def test_limpar(self):
        """Permite limpar a memória mais de uma vez."""
        memoria.guardar_preferencias({"fonte": "ITJobs API"})
        memoria.limpar_memoria()
        memoria.limpar_memoria()
        self.assertFalse(self.ficheiro.exists())
