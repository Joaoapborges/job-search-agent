import unittest
from unittest.mock import ANY, call, patch

import requests

from src.agente import (
    COMPARAR, METODO_EMBEDDINGS, METODO_TFIDF, executar_pesquisa, planear, recolher_ofertas
)


class TestAgente(unittest.TestCase):
    def setUp(self):
        """Define um pedido comum aos dois tipos de recolha."""
        self.pedido = {
            "fonte": "Dados sintéticos",
            "areas": ["Backend"],
            "competencias": ["SQL"],
            "metodo": METODO_TFIDF,
            "filtros": {"localizacao": "Porto", "nivel": None},
            "limite": 1,
            "limite_api": 50
        }

    @patch("src.ranking_embeddings.ordenar_por_embeddings", return_value=[])
    @patch("src.ranking_tfidf.ordenar_por_tfidf", return_value=[{}])
    @patch("src.itjobs_api.pesquisar_varios_termos")
    def test_comparacao_partilha_ofertas(self, pesquisar, tfidf, embeddings):
        """Uma lista vazia de um método não provoca outra recolha."""
        from src.normalizacao import normalizar_oferta
        from src.filtros import filtrar_ofertas

        self.pedido.update(fonte="ITJobs API", metodo=COMPARAR)
        oferta = {"title": "Backend", "company": {"name": "Exemplo"}, "slug": "backend"}
        pesquisar.return_value = [
            dict(oferta, id=1, locations=[{"name": "Porto"}]),
            dict(oferta, id=2, locations=[{"name": "Lisboa"}])
        ]
        with patch("src.normalizacao.normalizar_oferta", wraps=normalizar_oferta) as normalizar, \
                patch("src.agente.filtrar_ofertas", wraps=filtrar_ofertas) as filtrar:
            resultados, estado = executar_pesquisa(self.pedido)

        pesquisar.assert_called_once_with(pesquisa="Backend, SQL", limit=50, registo=ANY)
        self.assertEqual(normalizar.call_count, 2)
        filtrar.assert_called_once()
        ofertas = tfidf.call_args.args[0]
        self.assertEqual([o["id"] for o in ofertas], ["ITJ-1"])
        for ordenar in (tfidf, embeddings):
            ordenar.assert_called_once_with(ofertas, "Backend SQL", limite=1)
            self.assertIs(ordenar.call_args.args[0], ofertas)
        self.assertEqual(resultados[METODO_EMBEDDINGS], [])
        self.assertEqual(estado["recomendadas"], {METODO_TFIDF: 1, METODO_EMBEDDINGS: 0})

    @patch("src.ranking_embeddings.ordenar_por_embeddings", side_effect=[[], [{}]])
    @patch("src.ranking_tfidf.ordenar_por_tfidf", side_effect=[[], [{}]])
    @patch("src.itjobs_api.pesquisar_varios_termos")
    def test_comparacao_com_tentativa_alternativa(self, pesquisar, tfidf, embeddings):
        """Cada tentativa recolhe uma vez e entrega o mesmo lote aos dois métodos."""
        self.pedido.update(fonte="ITJobs API", metodo=COMPARAR)
        oferta = {"title": "Backend SQL", "company": {"name": "Exemplo"}, "slug": "backend",
                  "locations": [{"name": "Porto"}]}
        pesquisar.side_effect = [[dict(oferta, id=1)], [dict(oferta, id=2)]]
        executar_pesquisa(self.pedido)
        self.assertEqual(pesquisar.call_args_list, [
            call(pesquisa="Backend, SQL", limit=50, registo=ANY),
            call(pesquisa="", limit=50, registo=ANY)
        ])
        self.assertEqual(tfidf.call_count, 2)
        self.assertEqual(tfidf.call_args_list, embeddings.call_args_list)
        for indice, chamada in enumerate(tfidf.call_args_list):
            ofertas, perfil = chamada.args
            self.assertIs(ofertas, embeddings.call_args_list[indice].args[0])
            self.assertEqual([o["id"] for o in ofertas], [f"ITJ-{indice + 1}"])
            self.assertEqual(perfil, "Backend SQL")

    @patch("src.ranking_embeddings.ordenar_por_embeddings", return_value=[{}])
    @patch("src.ranking_tfidf.ordenar_por_tfidf", side_effect=ValueError("interno"))
    def test_comparacao_parcial(self, tfidf, embeddings):
        """Uma falha no primeiro método permite executar o segundo."""
        self.pedido.update(metodo=COMPARAR)
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual(estado["estado"], "Parcial")
        self.assertEqual(resultados[METODO_EMBEDDINGS], [{}])
        self.assertIn("TF-IDF", estado["erros"][METODO_TFIDF])
        self.assertNotIn("interno", str(estado))

    def test_plano(self):
        """Distingue fontes, termos, filtros e métodos."""
        local = planear(self.pedido)
        self.assertEqual(local["termos"], "")
        self.assertEqual(local["filtros"], {"localizacao": "Porto"})
        self.pedido.update(fonte="ITJobs API", metodo=METODO_EMBEDDINGS)
        remoto = planear(self.pedido)
        self.assertEqual(remoto["termos"], "Backend, SQL")
        self.assertEqual(remoto["perfil"], "Backend SQL")
        self.assertEqual(remoto["metodo"], METODO_EMBEDDINGS)
        self.pedido["areas"] = []
        self.assertEqual(planear(self.pedido)["termos"], "SQL")

    def test_perfil_vazio(self):
        """Rejeita um pedido sem perfil antes de consultar a fonte."""
        self.pedido.update(areas=[], competencias=[], extras=" ")
        with self.assertRaises(ValueError):
            executar_pesquisa(self.pedido)

    def test_estado_local(self):
        """Confirma os contadores, o limite e o isolamento do estado."""
        ofertas = recolher_ofertas(planear(self.pedido))
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual(estado["carregadas"], len(ofertas))
        self.assertEqual(estado["filtradas"], sum(
            o["localizacao"] == "Porto" for o in ofertas
        ))
        self.assertEqual(len(resultados), 1)
        self.assertEqual(estado["recomendadas"], 1)
        self.assertEqual(estado["estado"], "Concluída")
        self.assertEqual(estado["etapa"], "Fim")
        self.assertEqual(len(estado["ferramentas"]), 2)
        self.pedido["areas"].clear()
        self.assertEqual(estado["preferencias"]["areas"], ["Backend"])

    @patch("src.itjobs_api.pesquisar_varios_termos")
    def test_ampliar_sem_perder_filtros(self, pesquisar):
        """Recupera uma oferta da lista geral e exclui outra fora do Porto."""
        oferta = {
            "id": 1, "title": "Junior Backend", "company": {"name": "Exemplo"},
            "locations": [{"name": "Lisboa"}], "slug": "backend", "workModel": 1
        }
        porto = dict(oferta, id=2, locations=[{"name": "Porto"}])
        pesquisar.side_effect = [[oferta], [oferta, porto]]
        self.pedido.update(fonte="ITJobs API")
        self.pedido["filtros"].update(nivel="Júnior", modalidade="Remoto")
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual(pesquisar.call_args_list, [
            call(pesquisa="Backend, SQL", limit=50, registo=ANY),
            call(pesquisa="", limit=50, registo=ANY)
        ])
        self.assertEqual(resultados[0]["id"], "ITJ-2")
        self.assertEqual(estado["filtradas"], 1)
        self.assertEqual(estado["carregadas"], 2)
        self.assertEqual(len(estado["ferramentas"]), 4)
        inicial, geral = estado["plano"]
        self.assertEqual(inicial["filtros"], geral["filtros"])
        self.assertIn("lista geral", estado["decisoes"][0])

    @patch("src.ranking_embeddings.carregar_modelo")
    @patch("src.itjobs_api.pesquisar_varios_termos", return_value=[])
    def test_parar_sem_ofertas(self, pesquisar, carregar):
        """Evita ciclos e o carregamento desnecessário do modelo."""
        self.pedido.update(fonte="ITJobs API", metodo=METODO_EMBEDDINGS)
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual(resultados, [])
        self.assertEqual(estado["estado"], "Sem resultados")
        self.assertEqual(pesquisar.call_count, 2)
        carregar.assert_not_called()

    @patch("src.itjobs_api.pesquisar_varios_termos", side_effect=ValueError)
    def test_erro_recolha(self, pesquisar):
        """Distingue falhas de recolha de pesquisas sem resultados."""
        self.pedido.update(fonte="ITJobs API")
        _, estado = executar_pesquisa(self.pedido)
        self.assertEqual(estado["estado"], "Erro")
        self.assertEqual(estado["etapa"], "Recolha")
        pesquisar.assert_called_once()

    def test_limite_e_duplicados(self):
        """Aplica o limite à API sem cortar o perfil usado na ordenação."""
        self.pedido.update(fonte="ITJobs API", areas=["Backend", "Cloud", "DevOps"],
                           competencias=[" backend ", "Python", "SQL", "Git"])
        plano = planear(self.pedido)
        self.assertEqual(plano["termos"], "Backend, Cloud, Python, DevOps, SQL")
        self.assertIn("Git", plano["perfil"])

    @patch("src.itjobs_api.pesquisar_ofertas")
    def test_recuperar_timeout(self, pesquisar):
        """Repete só o segundo termo e mantém uma oferta por ID."""
        oferta = {"id": 1, "title": "Backend SQL", "company": {"name": "Teste"},
                  "locations": [{"name": "Porto"}], "slug": "backend"}
        pesquisar.side_effect = [[oferta], requests.Timeout("privado"), [oferta]]
        self.pedido["fonte"] = "ITJobs API"
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual([c.kwargs["pesquisa"] for c in pesquisar.call_args_list],
                         ["Backend", "SQL", "SQL"])
        self.assertEqual(estado["carregadas"], 1)
        self.assertEqual(len(resultados), 1)
        self.assertIn("Tempo de espera", str(estado["decisoes"]))
        self.assertNotIn("privado", str(estado))

    @patch("src.itjobs_api.pesquisar_ofertas", side_effect=requests.ConnectionError)
    def test_ligacao_indisponivel(self, pesquisar):
        """Sugere dados locais sem mudar a fonte nem ampliar a pesquisa."""
        self.pedido["fonte"] = "ITJobs API"
        resultados, estado = executar_pesquisa(self.pedido)
        self.assertEqual(pesquisar.call_count, 2)
        self.assertEqual(resultados, [])
        self.assertIn("dados sintéticos", estado["erro"])
        self.assertEqual(len(estado["plano"]), 1)

    @patch("src.itjobs_api.pesquisar_ofertas")
    def test_chave_invalida(self, pesquisar):
        """Não repete um pedido recusado."""
        self.pedido["fonte"] = "ITJobs API"
        resposta = requests.Response()
        resposta.status_code = 401
        pesquisar.side_effect = requests.HTTPError(response=resposta)
        _, estado = executar_pesquisa(self.pedido)
        pesquisar.assert_called_once()
        self.assertIn("chave", estado["erro"])

    @patch("src.itjobs_api.pesquisar_ofertas", return_value=[])
    def test_texto_livre_lista_geral(self, pesquisar):
        """Ignora seleções anteriores e não envia a descrição à API."""
        self.pedido.update(fonte="ITJobs API", modo="Texto livre", descricao="Uso Python")
        executar_pesquisa(self.pedido)
        pesquisar.assert_called_once_with(limit=50, pesquisa=None)
        self.pedido["descricao"] = " "
        with self.assertRaises(ValueError):
            executar_pesquisa(self.pedido)
        pesquisar.assert_called_once()

    @patch("src.ranking_embeddings.carregar_modelo")
    def test_texto_livre_embeddings(self, carregar):
        """Verifica a descrição recebida pelo modelo e o filtro independente."""
        descricao = "Procuro estágio em software e robótica."
        self.pedido.update(modo="Texto livre", descricao=descricao, metodo=METODO_EMBEDDINGS)
        modelo = carregar.return_value
        modelo.encode.side_effect = lambda textos: [[1, 0] for texto in textos]
        resultados, _ = executar_pesquisa(self.pedido)
        modelo.encode.assert_called_with([descricao])
        self.assertEqual(resultados[0]["localizacao"], "Porto")
