"""Planeia e executa pesquisas com regras explícitas."""

from copy import deepcopy
from itertools import zip_longest

from requests import HTTPError, RequestException

from src.filtros import filtrar_ofertas
from src.preparacao import carregar_ofertas, preparar_oferta


METODO_EMBEDDINGS = "Embeddings (similaridade semântica)"
METODO_TFIDF = "TF-IDF (similaridade lexical)"
COMPARAR = "Comparar ambos"
METODOS = (METODO_TFIDF, METODO_EMBEDDINGS)


def planear(preferencias):
    """Escolhe a recolha, os filtros ativos e o método de ordenação."""
    areas = preferencias.get("areas", [])
    competencias = preferencias.get("competencias", [])
    extras = preferencias.get("extras", "")
    if preferencias.get("modo") == "Texto livre":
        areas, competencias = [], []
        perfil = preferencias.get("descricao", "").strip()
        if not perfil:
            raise ValueError("Descreve o teu perfil.")
    else:
        perfil = " ".join(areas + competencias + [extras]).strip()
    if not perfil:
        raise ValueError("Seleciona pelo menos uma área ou competência.")

    termos = ""
    identificadas = []
    decisao = ""
    recolha = "Carregar dados sintéticos"
    if preferencias["fonte"] == "ITJobs API":
        from src.itjobs_api import selecionar_termos

        if preferencias.get("modo") == "Texto livre" and preferencias.get("planeamento_semantico"):
            from src.planeamento_semantico import identificar_areas, LIMIAR

            try:
                identificadas = identificar_areas(perfil, LIMIAR)
            except Exception:
                # Uma falha do modelo não impede a consulta à lista geral.
                decisao = "Falha no planeamento semântico. Consultar a lista geral do ITJobs."
            else:
                areas = [area["termo"] for area in identificadas]
                if areas:
                    decisao = f"Pesquisar as áreas com similaridade igual ou superior a {LIMIAR:.2f} (até três)."
                else:
                    decisao = f"Nenhuma área atingiu o limiar de {LIMIAR:.2f}. Consultar a lista geral."

        # Alternar para que as áreas não esgotem o limite de pedidos.
        pares = zip_longest(areas, competencias, fillvalue="")
        termos = ", ".join(selecionar_termos(t for par in pares for t in par))
        recolha = "Pesquisar no ITJobs" if termos else "Listar ofertas do ITJobs"

    filtros = {
        nome: valor for nome, valor in preferencias.get("filtros", {}).items()
        if valor
    }
    return {
        "fonte": preferencias["fonte"],
        "perfil": perfil,
        "recolha": recolha,
        "termos": termos,
        "areas_identificadas": identificadas,
        "decisao_semantica": decisao,
        "filtros": filtros,
        "metodo": preferencias["metodo"],
        "limite": preferencias.get("limite", 5),
        "limite_api": preferencias.get("limite_api", 500)
    }


def recolher_ofertas(plano, registo=None):
    """Obtém ofertas preparadas da fonte escolhida."""
    if plano["fonte"] == "Dados sintéticos":
        return carregar_ofertas()

    from src.itjobs_api import pesquisar_varios_termos
    from src.normalizacao import normalizar_oferta

    ofertas = pesquisar_varios_termos(
        pesquisa=plano["termos"], limit=plano["limite_api"], registo=registo
    )
    return [preparar_oferta(normalizar_oferta(oferta)) for oferta in ofertas]


def filtrar_e_recomendar(ofertas, plano, estado):
    """Aplica apenas os filtros pedidos e evita ordenar uma lista vazia."""
    if plano["filtros"]:
        estado["etapa"] = "Filtragem"
        ofertas = filtrar_ofertas(ofertas, **plano["filtros"])
    estado["filtradas"] = len(ofertas)
    if plano["metodo"] == COMPARAR:
        return comparar_metodos(ofertas, plano, estado)
    if not ofertas:
        return []

    estado["etapa"] = "Recomendação"
    return ordenar(ofertas, plano, plano["metodo"])


def ordenar(ofertas, plano, metodo):
    """Carrega apenas o algoritmo escolhido e aplica o limite do plano."""
    try:
        if metodo == METODO_EMBEDDINGS:
            from src.ranking_embeddings import ordenar_por_embeddings as recomendar
        else:
            from src.ranking_tfidf import ordenar_por_tfidf as recomendar

        return recomendar(ofertas, plano["perfil"], limite=plano["limite"])
    except Exception as erro:
        if metodo == METODO_EMBEDDINGS:
            raise RuntimeError(
                "Não foi possível carregar ou executar o modelo de embeddings. "
                "Verifica a ligação à Internet na primeira utilização ou escolhe TF-IDF."
            ) from erro
        raise RuntimeError("Não foi possível ordenar as ofertas com TF-IDF.") from erro


def comparar_metodos(ofertas, plano, estado):
    """Ordena a mesma lista filtrada e isola as falhas de cada método."""
    resultados = {metodo: [] for metodo in METODOS}
    estado["erros"] = {}
    if not ofertas:
        return resultados

    estado["etapa"] = "Comparação"
    for metodo in METODOS:
        estado["ferramentas"].append(metodo)
        try:
            resultados[metodo] = ordenar(ofertas, plano, metodo)
        except RuntimeError as erro:
            estado["erros"][metodo] = str(erro)
            estado["decisoes"].append(str(erro))
        else:
            total = len(resultados[metodo])
            estado["decisoes"].append(f"{metodo} — {total} recomendações.")
    return resultados


def registar_erro(estado, mensagem):
    """Regista uma mensagem segura, sem URLs ou credenciais da API."""
    estado["erro"] = mensagem
    estado["estado"] = "Erro"
    estado["decisoes"].append(mensagem)
    return [], estado


def executar_pesquisa(preferencias):
    """Executa o plano e admite uma única ampliação da pesquisa por termos."""
    plano = planear(preferencias)
    comparar = plano["metodo"] == COMPARAR
    estado = {
        "preferencias": deepcopy(preferencias),
        "plano": [plano],
        "etapa": "Planeamento",
        "ferramentas": [],
        "decisoes": [],
        "carregadas": 0,
        "filtradas": 0,
        "recomendadas": 0,
        "estado": "Em execução"
    }

    if plano["decisao_semantica"]:
        estado["ferramentas"].append("Planeamento semântico")
        estado["decisoes"].append(plano["decisao_semantica"])

    while True:
        estado["etapa"] = "Recolha"
        estado["ferramentas"].append("Recolha e preparação")
        try:
            ofertas = recolher_ofertas(plano, estado["decisoes"])
        except RequestException as erro:
            if isinstance(erro, HTTPError) and erro.response is not None:
                if erro.response.status_code in (401, 403):
                    return registar_erro(estado, "Acesso recusado. Verifica a chave do ITJobs.")
            return registar_erro(estado, "ITJobs indisponível. Podes escolher dados sintéticos.")
        except (OSError, ValueError, KeyError, TypeError):
            mensagem = "Não foi possível carregar as ofertas."
            if plano["fonte"] == "ITJobs API":
                mensagem += " Verifica a configuração do ITJobs ou escolhe dados sintéticos."
            return registar_erro(estado, mensagem)

        # Os contadores descrevem a tentativa atual, sem somar duplicados.
        estado["carregadas"] = len(ofertas)
        estado["ferramentas"].append("Filtragem e recomendação")
        try:
            resultados = filtrar_e_recomendar(ofertas, plano, estado)
        except RuntimeError as erro:
            return registar_erro(estado, str(erro))

        # Só ampliar uma pesquisa comum se nenhum método encontrou ofertas.
        ha_resultados = any(resultados.values()) if comparar else bool(resultados)
        if ha_resultados or estado.get("erros") or not plano["termos"]:
            break

        estado["decisoes"].append(
            f"Sem recomendações entre {len(ofertas)} ofertas "
            f"({estado['filtradas']} após filtros). Consultar a lista geral "
            "do ITJobs mantendo o perfil e todos os filtros."
        )
        plano = dict(plano, termos="", recolha="Listar ofertas do ITJobs",
                     areas_identificadas=[], decisao_semantica="")
        estado["plano"].append(plano)

    if comparar:
        estado["recomendadas"] = {
            metodo: len(lista) for metodo, lista in resultados.items()
        }
    else:
        estado["recomendadas"] = len(resultados)

    estado["etapa"] = "Fim"
    if estado.get("erros"):
        estado["estado"] = "Erro" if len(estado["erros"]) == len(METODOS) else "Parcial"
    else:
        estado["estado"] = "Concluída" if ha_resultados else "Sem resultados"
        estado["decisoes"].append(
            "Apresentar recomendações." if ha_resultados else
            "Terminar sem recomendações e manter os filtros."
        )
    return resultados, estado
