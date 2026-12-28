"""Verifica as métricas experimentais com exemplos calculáveis à mão."""

import unittest
from math import log2
from unittest.mock import patch

from avaliacao.comparar import ler_rotulos, metricas


class TestRotulos(unittest.TestCase):
    def setUp(self):
        self.ofertas = [{"id": "SYN-001"}, {"id": "SYN-002"}]
        self.perfis = [{"id": "P1"}, {"id": "P2"}]

    @patch("avaliacao.comparar.ler")
    def test_aceita_corpus_com_tamanho_variavel(self, ler):
        ler.return_value = [
            {"id": "SYN-002", "P1": "0", "P2": "1"},
            {"id": "SYN-001", "P1": "2", "P2": "0"},
        ]
        self.assertEqual(ler_rotulos(self.ofertas, self.perfis), {
            "P1": {"SYN-001": 2, "SYN-002": 0},
            "P2": {"SYN-001": 0, "SYN-002": 1},
        })

    @patch("avaliacao.comparar.ler")
    def test_rejeita_ids_repetidos_nos_rotulos(self, ler):
        ler.return_value = [{"id": "SYN-001"}, {"id": "SYN-001"}, {"id": "SYN-002"}]
        with self.assertRaisesRegex(ValueError, "IDs repetidos.*SYN-001"):
            ler_rotulos(self.ofertas, self.perfis)

    @patch("avaliacao.comparar.ler")
    def test_rejeita_ids_em_falta_e_fora_do_corpus(self, ler):
        ler.return_value = [{"id": "SYN-001"}, {"id": "SYN-003"}]
        with self.assertRaisesRegex(ValueError, "IDs em falta: 1.*IDs fora do corpus: 1"):
            ler_rotulos(self.ofertas, self.perfis)

    @patch("avaliacao.comparar.ler")
    def test_rejeita_graus_em_falta_ou_invalidos(self, ler):
        for grau in (None, "", "texto", "3"):
            with self.subTest(grau=grau):
                ler.return_value = [
                    {"id": "SYN-001", "P1": "2", "P2": grau},
                    {"id": "SYN-002", "P1": "0", "P2": "1"},
                ]
                with self.assertRaisesRegex(ValueError, "SYN-001, perfil P2"):
                    ler_rotulos(self.ofertas, self.perfis)


class TestAvaliacao(unittest.TestCase):
    def test_lista_curta(self):
        """As posições vazias contam na precisão e o ideal inclui ofertas omitidas."""
        precisao, ndcg = metricas([1], [1, 2, 0])
        self.assertEqual(precisao, 0.2)
        self.assertAlmostEqual(ndcg, 1 / (3 + 1 / log2(3)))

    def test_ordem_ideal(self):
        """Só as cinco primeiras posições contribuem para a avaliação."""
        valores = [2, 2, 1, 1, 1, 1]
        self.assertEqual(metricas(valores, valores), (1, 1))

    def test_sem_relevantes(self):
        """Evita divisão por zero quando todos os rótulos são zero."""
        self.assertEqual(metricas([], [0, 0]), (0, 0))

    def test_troca_de_ordem(self):
        """Trocar graus distintos altera apenas a métrica sensível à ordem."""
        precisao, ndcg = metricas([1, 2], [2, 1])
        self.assertEqual(precisao, 0.4)
        self.assertAlmostEqual(ndcg, (1 + 3 / log2(3)) / (3 + 1 / log2(3)))
