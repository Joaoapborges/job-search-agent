# Testa a comunicação com a API do ITJobs através de respostas simuladas.

import unittest
from unittest.mock import patch, Mock

from src.itjobs_api import pesquisar_ofertas


class TestITJobsAPI(unittest.TestCase):

    @patch("src.itjobs_api.requests.get")
    @patch.dict("os.environ", {"ITJOBS_API_KEY": "chave_teste"})
    def test_pesquisar_ofertas(self, mock_get):
        resposta = Mock()

        resposta.json.return_value = {
            "results": [
                {
                    "id": 123,
                    "title": "Junior Python Developer"
                }
            ]
        }

        mock_get.return_value = resposta

        ofertas = pesquisar_ofertas(limit=1)

        self.assertEqual(len(ofertas), 1)
        self.assertEqual(ofertas[0]["id"], 123)

        mock_get.assert_called_once()
        resposta.raise_for_status.assert_called_once()

    @patch.dict("os.environ", {"ITJOBS_API_KEY": ""})
    def test_sem_api_key(self):
        with self.assertRaises(ValueError):
            pesquisar_ofertas()

    @patch("src.itjobs_api.requests.get")
    @patch.dict("os.environ", {"ITJOBS_API_KEY": "chave_teste"})
    def test_sem_ofertas(self, mock_get):
        resposta = Mock()
        resposta.json.return_value = {"results": []}
        mock_get.return_value = resposta

        ofertas = pesquisar_ofertas()

        self.assertEqual(ofertas, [])


if __name__ == "__main__":
    unittest.main()