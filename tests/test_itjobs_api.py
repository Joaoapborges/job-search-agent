# Testa a comunicação com a API do ITJobs através de respostas simuladas.

import unittest
from io import StringIO
from unittest.mock import patch, Mock

from requests import HTTPError

from src.itjobs_api import pesquisar_ofertas, pesquisar_varios_termos

class TestITJobsAPI(unittest.TestCase):

    @patch("sys.argv", ["src.main", "--fonte", "itjobs"])
    @patch("sys.stderr", new_callable=StringIO)
    @patch("src.main.pesquisar_ofertas", side_effect=HTTPError("api_key=chave_ficticia"))
    def test_terminal_oculta_chave(self, pesquisar, erros):
        """Confirma que o terminal não mostra os parâmetros do pedido falhado."""
        from src.main import main

        with self.assertRaises(SystemExit) as saida:
            main()
        self.assertEqual(saida.exception.code, 1)
        self.assertIn("ITJobs", erros.getvalue())
        self.assertNotIn("chave_ficticia", erros.getvalue())
        pesquisar.assert_called_once()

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

    @patch("src.itjobs_api.pesquisar_ofertas")
    def test_pesquisar_varios_termos(self, mock_pesquisa):
        mock_pesquisa.side_effect = [
            [{"id": 1}, {"id": 2}],
            [{"id": 2}, {"id": 3}]
        ]

        ofertas = pesquisar_varios_termos("java,software")

        self.assertEqual(len(ofertas), 3)
        self.assertEqual(mock_pesquisa.call_count, 2)


if __name__ == "__main__":
    unittest.main()
