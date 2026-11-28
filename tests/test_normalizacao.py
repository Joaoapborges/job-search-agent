# Testa a normalização dos dados e a identificação da senioridade.

import unittest

from src.normalizacao import identificar_nivel, normalizar_oferta


class TestNormalizacao(unittest.TestCase):

    def test_estagio(self):
        self.assertEqual(
            identificar_nivel("Backend Developer Internship"),
            "Estágio"
        )

    def test_junior(self):
        self.assertEqual(
            identificar_nivel("Junior Python Developer"),
            "Júnior"
        )

    def test_intermedio(self):
        self.assertEqual(
            identificar_nivel("Mid-Level Microsoft BI Developer"),
            "Intermédio"
        )

    def test_senior(self):
        self.assertEqual(
            identificar_nivel("Senior Software Developer"),
            "Sénior"
        )

    def test_nivel_na_descricao(self):
        self.assertEqual(
            identificar_nivel(
                "AI Solutions Architect",
                "Senioridade: Senior;"
            ),
            "Sénior"
        )

    def test_nivel_desconhecido(self):
        self.assertEqual(
            identificar_nivel("Apache Kafka Devops"),
            "Desconhecido"
        )

    def test_normalizar_oferta(self):
        oferta = {
            "id": 123,
            "title": "Junior Python Developer",
            "company": {"name": "Empresa Teste"},
            "locations": [
                {"name": "Lisboa"},
                {"name": "Porto"}
            ],
            "workModel": 2,
            "body": "<p>Desenvolvimento em <b>Python</b>.</p>",
            "slug": "junior-python-developer"
        }

        resultado = normalizar_oferta(oferta)

        self.assertEqual(resultado["id"], "ITJ-123")
        self.assertEqual(resultado["titulo"], "Junior Python Developer")
        self.assertEqual(resultado["empresa"], "Empresa Teste")
        self.assertEqual(resultado["localizacao"], "Lisboa, Porto")
        self.assertEqual(resultado["modalidade"], "Híbrido")
        self.assertEqual(resultado["nivel"], "Júnior")
        self.assertNotIn("<", resultado["descricao"])
        self.assertIn("Python", resultado["descricao"])
        self.assertEqual(resultado["competencias"], [])
        self.assertEqual(resultado["fonte"], "itjobs")
        self.assertEqual(
            resultado["url"],
            "https://www.itjobs.pt/oferta/123/junior-python-developer"
        )

    def test_normalizar_campos_opcionais_em_falta(self):
        oferta = {
            "id": 456,
            "title": "Software Developer",
            "company": {"name": "Empresa Teste"},
            "slug": "software-developer"
        }

        resultado = normalizar_oferta(oferta)

        self.assertEqual(resultado["localizacao"], "")
        self.assertEqual(resultado["modalidade"], "Desconhecida")
        self.assertEqual(resultado["nivel"], "Desconhecido")
        self.assertEqual(resultado["descricao"], "")
        self.assertEqual(resultado["competencias"], [])


if __name__ == "__main__":
    unittest.main()