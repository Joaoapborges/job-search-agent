# Testa a ordenação por TF-IDF e a sua integração com os filtros.

import unittest

from src.ranking_tfidf import ordenar_por_tfidf
from src.filtros import filtrar_ofertas


class TestRankingTFIDF(unittest.TestCase):

    def setUp(self):
        self.ofertas = [
            {
                "id": "SYN-001",
                "localizacao": "Porto",
                "texto_pesquisa": (
                    "Backend Developer Python SQL APIs REST"
                )
            },
            {
                "id": "SYN-002",
                "localizacao": "Lisboa",
                "texto_pesquisa": (
                    "Assistente de contabilidade e faturacao"
                )
            },
            {
                "id": "SYN-003",
                "localizacao": "Porto",
                "texto_pesquisa": (
                    "Programador Python backend"
                )
            }
        ]

    def test_oferta_mais_relevante(self):
        resultados = ordenar_por_tfidf(
            self.ofertas, "Python SQL APIs REST"
        )

        self.assertEqual(resultados[0]["id"], "SYN-001")

    def test_ordem_decrescente(self):
        resultados = ordenar_por_tfidf(
            self.ofertas, "Python backend SQL"
        )

        pontuacoes = [
            oferta["pontuacao"] for oferta in resultados
        ]

        self.assertEqual(
            pontuacoes, sorted(pontuacoes, reverse=True)
        )

    def test_limite_resultados(self):
        resultados = ordenar_por_tfidf(
            self.ofertas, "Python", limite=1
        )

        self.assertEqual(len(resultados), 1)

    def test_lista_vazia(self):
        resultados = ordenar_por_tfidf(
            [], "Python Developer"
        )

        self.assertEqual(resultados, [])

    def test_perfil_vazio(self):
        resultados = ordenar_por_tfidf(
            self.ofertas, ""
        )

        self.assertEqual(resultados, [])

    def test_sem_correspondencias(self):
        resultados = ordenar_por_tfidf(
            self.ofertas, "enfermagem medicina"
        )

        self.assertEqual(resultados, [])

    def test_integracao_com_filtros(self):
        ofertas_porto = filtrar_ofertas(
            self.ofertas, localizacao="Porto"
        )

        resultados = ordenar_por_tfidf(
            ofertas_porto, "Python SQL backend"
        )

        self.assertTrue(resultados)

        for oferta in resultados:
            self.assertEqual(oferta["localizacao"], "Porto")


if __name__ == "__main__":
    unittest.main()
