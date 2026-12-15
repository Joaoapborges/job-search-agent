import unittest
from unittest.mock import patch

from src.ranking_embeddings import ordenar_por_embeddings


class TestRankingEmbeddings(unittest.TestCase):

    def setUp(self):
        """Substitui o modelo por vetores conhecidos, sem acesso à rede."""
        simulacao = patch("src.ranking_embeddings.carregar_modelo")
        self.carregar = simulacao.start()
        self.addCleanup(simulacao.stop)

        vetores = {
            "perfil": [1, 0],
            "SQL": [3, 4],
            "Backend": [1, 0],
            "Design": [0, 1],
            "Vendas": [-1, 0]
        }
        self.carregar.return_value.encode.side_effect = (
            lambda textos: [vetores[texto] for texto in textos]
        )
        self.ofertas = [
            {"texto_pesquisa": texto}
            for texto in ["SQL", "Backend", "Design", "Vendas"]
        ]

    def test_ordem_e_pontuacoes_positivas(self):
        resultados = ordenar_por_embeddings(self.ofertas, "perfil")
        self.assertEqual(
            [oferta["texto_pesquisa"] for oferta in resultados],
            ["Backend", "SQL"]
        )
        self.assertAlmostEqual(resultados[0]["pontuacao"], 1.0)
        self.assertAlmostEqual(resultados[1]["pontuacao"], 0.6)

    def test_limite(self):
        resultados = ordenar_por_embeddings(self.ofertas, "perfil", limite=1)
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["texto_pesquisa"], "Backend")

    def test_preserva_ofertas_originais(self):
        ordenar_por_embeddings(self.ofertas, "perfil")
        for oferta in self.ofertas:
            self.assertNotIn("pontuacao", oferta)

    def test_ignora_texto_em_branco(self):
        ofertas = [{"texto_pesquisa": "  "}, self.ofertas[0]]
        resultados = ordenar_por_embeddings(ofertas, "perfil")
        self.assertEqual(resultados[0]["texto_pesquisa"], "SQL")

    def test_sem_pesquisa_nao_carrega_modelo(self):
        casos = [
            ([], "perfil", 5),
            ([{"texto_pesquisa": ""}], "perfil", 5),
            (self.ofertas, "   ", 5),
            (self.ofertas, "perfil", 0),
            (self.ofertas, "perfil", -1)
        ]
        for ofertas, perfil, limite in casos:
            with self.subTest(ofertas=ofertas, perfil=perfil, limite=limite):
                self.assertEqual(ordenar_por_embeddings(ofertas, perfil, limite), [])
        self.carregar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
