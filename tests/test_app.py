import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import ANY, patch

from streamlit.testing.v1 import AppTest


class TestInterface(unittest.TestCase):

    def setUp(self):
        """Prepara uma pesquisa local sem pedidos à API."""
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        memoria = patch("src.memoria.FICHEIRO", Path(pasta.name) / "memoria.json")
        memoria.start()
        self.addCleanup(memoria.stop)
        self.app = AppTest.from_file("../app.py", default_timeout=30).run()
        self.app.text_input[0].set_value("Backend SQL")
        self.app.text_input[1].set_value("Porto")

    @patch("src.ranking_embeddings.carregar_modelo")
    def test_tfidf_predefinido(self, carregar):
        """Confirma que a pesquisa inicial dispensa o modelo."""
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertIn("TF-IDF", self.app.caption[-1].value)
        self.assertTrue(self.app.get("progress"))
        self.assertIn("agente", self.app.expander[0].label)
        texto = " ".join(item.value for item in self.app.expander[0].text)
        self.assertIn("Carregar dados sintéticos", texto)
        self.assertIn("Filtragem e recomendação", texto)
        self.assertIn("Apresentar recomendações", texto)
        carregar.assert_not_called()

    @patch("src.itjobs_api.pesquisar_varios_termos", return_value=[])
    def test_lista_geral_sem_resultados(self, pesquisar):
        """Com competências livres, a lista geral só é pedida uma vez."""
        self.app.radio[0].set_value("ITJobs API").run()
        self.app.text_input[0].set_value("Backend SQL")
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        pesquisar.assert_called_once_with(pesquisa="", limit=500, registo=ANY)
        self.assertIn("Não foram encontradas", self.app.warning[0].value)

    @patch("src.ranking_embeddings.ordenar_por_embeddings")
    def test_embeddings_com_filtro_e_barras_validas(self, ordenar):
        """Verifica os filtros e os limites das barras de progresso."""
        from src.preparacao import carregar_ofertas

        oferta = carregar_ofertas()[0]
        ordenar.return_value = [
            dict(oferta, pontuacao=1.000001),
            dict(oferta, pontuacao=-0.001)
        ]
        self.app.radio(key="metodo").set_value("Embeddings (similaridade semântica)")
        self.app.button[0].click().run()

        self.assertFalse(self.app.exception)
        self.assertIn("Embeddings", self.app.caption[-1].value)
        ofertas, perfil = ordenar.call_args.args
        self.assertEqual(perfil, "Backend SQL")
        self.assertTrue(ofertas)
        self.assertTrue(all(o["localizacao"] == "Porto" for o in ofertas))
        barras = self.app.get("progress")
        self.assertEqual([barra.proto.value for barra in barras], [100, 0])

    @patch("src.ranking_embeddings.carregar_modelo", side_effect=OSError)
    def test_erro_do_modelo(self, carregar):
        """Confirma que uma falha do modelo interrompe a pesquisa."""
        self.app.radio(key="metodo").set_value("Embeddings (similaridade semântica)")
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertIn("modelo de embeddings", self.app.error[0].value)
        self.assertFalse(self.app.metric)
        self.assertIn("TF-IDF", self.app.error[0].value)

    @patch("src.ranking_embeddings.ordenar_por_embeddings")
    def test_comparacao_visual(self, ordenar):
        """Cada coluna apresenta a sua lista, mesmo com uma falha parcial."""
        ordenar.side_effect = lambda ofertas, perfil, limite: [
            dict(ofertas[0], titulo="Teste semântico", pontuacao=0.4321)
        ]
        self.app.radio(key="metodo").set_value("Comparar ambos")
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        colunas = self.app.get("column")
        primeira = next(i for i, coluna in enumerate(colunas)
                        if coluna.subheader and coluna.subheader[0].value.startswith("1. "))
        esquerda, direita = colunas[primeira:primeira + 2]
        self.assertEqual(direita.subheader[0].value, "1. Teste semântico")
        barra = direita.get("progress")[0].proto
        self.assertEqual(barra.text, "Similaridade: 0.4321")
        self.assertEqual(barra.value, 43)
        self.assertTrue(colunas[primeira + 2].subheader[0].value.startswith("2. "))
        self.assertFalse(colunas[primeira + 3].subheader)
        self.assertIn("não são diretamente comparáveis", self.app.info[-1].value)

        ordenar.side_effect = OSError
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertIn("modelo de embeddings", self.app.error[0].value)
        self.assertTrue(self.app.get("progress"))

    def test_memoria_e_texto_livre(self):
        """Guarda, recupera e limpa opções sem persistir o texto livre."""
        with TemporaryDirectory() as pasta:
            ficheiro = Path(pasta) / "memoria.json"
            with patch("src.memoria.FICHEIRO", ficheiro):
                self.app.radio(key="modo").set_value("Texto livre").run()
                self.app.text_area[0].set_value("Procuro estágio em Backend SQL")
                self.app.selectbox(key="limite").set_value(10)
                self.app.button[0].click().run()
                self.assertFalse(self.app.exception)
                self.assertTrue(self.app.get("progress"))
                self.assertNotIn("Backend SQL", ficheiro.read_text(encoding="utf-8"))
                nova = AppTest.from_file("../app.py", default_timeout=30).run()
                self.assertFalse(nova.exception)
                self.assertEqual(nova.selectbox(key="limite").value, 10)
                self.assertEqual(nova.text_area[0].value, "")
                nova.sidebar.button[0].click().run()
                self.assertFalse(ficheiro.exists())

    @patch("src.memoria.guardar_preferencias")
    @patch("src.memoria.carregar_preferencias")
    @patch("src.itjobs_api.pesquisar_ofertas", return_value=[])
    def test_recuperar_selecoes(self, pesquisar, carregar, guardar):
        """Recupera as seleções manuais ao iniciar a aplicação."""
        from src.memoria import opcoes_seguras

        carregar.return_value = opcoes_seguras({
            "fonte": "ITJobs API", "areas": ["Backend"], "competencias": ["Python"],
            "limite_api": 100, "filtros": {"modalidade": "Remoto"}
        })
        self.app = AppTest.from_file("../app.py", default_timeout=30).run()
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.selectbox(key="modalidade").value, "Remoto")
        self.assertEqual(pesquisar.call_args_list[0].kwargs,
                         {"limit": 100, "pesquisa": "Backend"})
        texto = " ".join(item.value for item in self.app.expander[0].text)
        self.assertIn("Backend, Python", texto)
        guardar.assert_called_once()

    @patch("src.itjobs_api.pesquisar_ofertas", return_value=[])
    @patch("src.ranking_embeddings.carregar_modelo")
    def test_explicacao_semantica(self, carregar, pesquisar):
        """Mostra o termo e a pontuação mesmo quando a pesquisa é ampliada."""
        from src.planeamento_semantico import AREAS

        carregar.return_value.encode.side_effect = lambda textos: [
            [1, 0] if t in ("Robôs", AREAS[12][1]) else [0, 1] for t in textos
        ]
        self.app.radio(key="fonte").set_value("ITJobs API")
        self.app.radio(key="modo").set_value("Texto livre").run()
        self.app.text_area[0].set_value("Robôs")
        self.app.checkbox(key="planeamento_semantico").check()
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(pesquisar.call_args_list[0].kwargs["pesquisa"], "Robotics")
        texto = " ".join(item.value for item in self.app.expander[0].text)
        self.assertIn("Robotics · similaridade 1.0000", texto)
