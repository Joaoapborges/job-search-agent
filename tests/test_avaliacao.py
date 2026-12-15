"""Verifica as métricas experimentais com exemplos calculáveis à mão."""

import unittest
from math import log2

from avaliacao.comparar import metricas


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
