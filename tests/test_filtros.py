# Testa os filtros de ofertas isoladamente e em combinação.

import unittest

from src.filtros import filtrar_ofertas


class TestFiltros(unittest.TestCase):

    def test_multiplas_localizacoes(self):
        ofertas = [
            {"localizacao": "Lisboa, Porto"},
            {"localizacao": "Braga"},
            {"localizacao": "Porto"}
        ]

        resultado = filtrar_ofertas(
            ofertas,
            localizacao="Porto"
        )

        self.assertEqual(len(resultado), 2)
        self.assertEqual(resultado[0]["localizacao"], "Lisboa, Porto")
        self.assertEqual(resultado[1]["localizacao"], "Porto")

    def setUp(self):
        """Dados de exemplo para os testes."""

        self.ofertas = [
            {
                "id": "SYN-001",
                "localizacao": "Porto",
                "nivel": "Estágio",
                "modalidade": "Híbrido"
            },
            {
                "id": "SYN-002",
                "localizacao": "Gaia",
                "nivel": "Júnior",
                "modalidade": "Presencial"
            },
            {
                "id": "SYN-003",
                "localizacao": "Porto",
                "nivel": "Júnior",
                "modalidade": "Remoto"
            }
        ]

    def test_sem_filtros(self):
        resultado = filtrar_ofertas(self.ofertas)
        self.assertEqual(len(resultado), 3)

    def test_filtrar_localizacao(self):
        resultado = filtrar_ofertas(
            self.ofertas, localizacao="Porto"
        )
        self.assertEqual(len(resultado), 2)

    def test_filtrar_nivel(self):
        resultado = filtrar_ofertas(
            self.ofertas, nivel="Estágio"
        )
        self.assertEqual(resultado[0]["id"], "SYN-001")

    def test_filtrar_modalidade(self):
        resultado = filtrar_ofertas(
            self.ofertas, modalidade="Remoto"
        )
        self.assertEqual(resultado[0]["id"], "SYN-003")

    def test_combinar_filtros(self):
        resultado = filtrar_ofertas(
            self.ofertas,
            localizacao="Porto",
            nivel="Estágio",
            modalidade="Híbrido"
        )
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["id"], "SYN-001")

    def test_sem_resultados(self):
        resultado = filtrar_ofertas(
            self.ofertas, localizacao="Lisboa"
        )
        self.assertEqual(resultado, [])

    def test_maiusculas_minusculas(self):
        resultado = filtrar_ofertas(
            self.ofertas, localizacao="PORTO"
        )
        self.assertEqual(len(resultado), 2)

    def test_espacos_no_filtro(self):
        resultado = filtrar_ofertas(
            self.ofertas, localizacao="  Porto  "
        )
        self.assertEqual(len(resultado), 2)


if __name__ == "__main__":
    unittest.main()
