"""Testa o planeamento sem descarregar modelos nem contactar o ITJobs."""

import unittest
from unittest.mock import patch

from src.agente import executar_pesquisa, planear, METODO_EMBEDDINGS, METODO_TFIDF
from src.planeamento_semantico import AREAS, identificar_areas, vetores_areas


class TestPlaneamentoSemantico(unittest.TestCase):
    def setUp(self):
        """Simula vetores conhecidos para as duas línguas."""
        self.pedido = {
            "fonte": "ITJobs API", "modo": "Texto livre",
            "descricao": "Procuro trabalho em desenvolvimento de software.",
            "planeamento_semantico": True, "metodo": METODO_TFIDF,
            "filtros": {"localizacao": "Porto"}, "limite_api": 50
        }
        simulacao = patch("src.ranking_embeddings.carregar_modelo")
        self.carregar = simulacao.start()
        self.addCleanup(simulacao.stop)
        self.addCleanup(vetores_areas.cache_clear)
        self.vetores = {
            self.pedido["descricao"]: [1, 0],
            AREAS[0][2]: [3, 4],  # Backend em inglês
            AREAS[1][1]: [4, 3],
            AREAS[2][1]: [1, 0],
            AREAS[3][1]: [5, 12]
        }
        self.carregar.return_value.encode.side_effect = (
            lambda textos: [self.vetores.get(t, [0, 1]) for t in textos]
        )

    def test_ordem_limite_e_limiar(self):
        """Retém três áreas, aceita a igualdade e reutiliza as descrições."""
        perfil = self.pedido["descricao"]
        areas = identificar_areas(perfil, limiar=0.3)
        self.assertEqual([a["termo"] for a in areas], ["Full Stack", "Frontend", "Backend"])
        self.assertAlmostEqual(areas[-1]["pontuacao"], 0.6)
        self.assertEqual(len(identificar_areas(perfil, limiar=0.8)), 2)
        self.assertEqual(self.carregar.return_value.encode.call_count, 3)

    def test_independente_do_ranking(self):
        """Mantém a descrição, os filtros e o método escolhido."""
        for metodo in (METODO_TFIDF, METODO_EMBEDDINGS):
            plano = planear(dict(self.pedido, metodo=metodo))
            self.assertEqual(plano["termos"], "Full Stack, Frontend, Backend")
            self.assertEqual(plano["metodo"], metodo)
            self.assertEqual(plano["perfil"], self.pedido["descricao"])
            self.assertEqual(plano["filtros"], self.pedido["filtros"])

    def test_sem_ativacao(self):
        """Dispensa o modelo fora do modo de texto livre do ITJobs."""
        self.assertEqual(planear(dict(self.pedido, planeamento_semantico=False))["termos"], "")
        planear(dict(self.pedido, fonte="Dados sintéticos"))
        manual = planear(dict(self.pedido, modo="Seleção manual", areas=["Cloud"]))
        self.assertEqual(manual["termos"], "Cloud")
        self.carregar.assert_not_called()

    @patch("src.itjobs_api.pesquisar_ofertas", return_value=[])
    def test_sem_correspondencia(self, pesquisar):
        """Consulta a lista geral uma única vez se nenhuma área passar o limiar."""
        self.vetores.clear()
        self.vetores[self.pedido["descricao"]] = [1, 0]
        _, estado = executar_pesquisa(self.pedido)
        pesquisar.assert_called_once_with(limit=50, pesquisa=None)
        self.assertIn("Nenhuma área", estado["decisoes"][0])

    @patch("src.itjobs_api.pesquisar_ofertas", return_value=[])
    def test_ampliacao(self, pesquisar):
        """Amplia a pesquisa sem voltar a executar o planeamento."""
        _, estado = executar_pesquisa(self.pedido)
        termos = [c.kwargs["pesquisa"] for c in pesquisar.call_args_list]
        self.assertEqual(termos, ["Full Stack", "Frontend", "Backend", None])
        self.assertEqual(len(estado["plano"][0]["areas_identificadas"]), 3)
        self.carregar.assert_called_once()

    @patch("src.itjobs_api.pesquisar_ofertas")
    def test_falha_modelo(self, pesquisar):
        """Continua com a lista geral e ordena com TF-IDF após uma falha."""
        self.carregar.side_effect = OSError("detalhe privado")
        pesquisar.return_value = [{
            "id": 1, "title": "Desenvolvimento de software", "slug": "software",
            "company": {"name": "Teste"}, "locations": [{"name": "Porto"}]
        }]
        resultados, estado = executar_pesquisa(self.pedido)
        pesquisar.assert_called_once_with(limit=50, pesquisa=None)
        self.assertEqual(len(resultados), 1)
        self.assertIn("Falha no planeamento", estado["decisoes"][0])
        self.assertNotIn("detalhe privado", str(estado))
