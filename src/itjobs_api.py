# Consulta a API do ITJobs para listar ou pesquisar ofertas de emprego.

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.itjobs.pt/job/list.json"
SEARCH_URL = "https://api.itjobs.pt/job/search.json"


def pesquisar_ofertas(limit=10, pesquisa=None):
    api_key = os.getenv("ITJOBS_API_KEY")

    if not api_key:
        raise ValueError("API Key do ITJobs não configurada.")

    parametros = {
        "api_key": api_key,
        "limit": limit
    }

    url = API_URL

    if pesquisa and pesquisa.strip():
        url = SEARCH_URL
        parametros["q"] = pesquisa.strip()

    cabecalhos = {
        "Accept": "application/json",
        "User-Agent": "JobSearchAgent/1.0"
    }

    resposta = requests.get(
        url,
        params=parametros,
        headers=cabecalhos,
        timeout=15
    )

    resposta.raise_for_status()

    return resposta.json()["results"]


MAX_TERMOS = 5


def selecionar_termos(termos):
    """Preserva a ordem e a grafia da primeira ocorrência de cada termo."""
    unicos = {}
    for termo in termos:
        termo = termo.strip()
        if termo:
            unicos.setdefault(termo.casefold(), termo)
    return list(unicos.values())[:MAX_TERMOS]


def consultar_termo(termo, limite, registo):
    """Repete apenas o pedido afetado por uma falha temporária."""
    nome = termo or "lista geral"
    for tentativa in (1, 2):
        registo.append(f"ITJobs — {nome}, tentativa {tentativa}.")
        try:
            return pesquisar_ofertas(limit=limite, pesquisa=termo)
        except requests.exceptions.SSLError:
            raise
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as erro:
            if isinstance(erro, requests.HTTPError):
                codigo = erro.response.status_code if erro.response is not None else None
                if codigo not in (408, 500, 502, 503, 504):
                    raise
                motivo = f"Erro HTTP {codigo}"
            elif isinstance(erro, requests.Timeout):
                motivo = "Tempo de espera excedido"
            else:
                motivo = "Falha de ligação"
            if tentativa == 2:
                registo.append(f"{motivo}. Limite de tentativas atingido.")
                raise
            registo.append(f"{motivo}. Repetir apenas este pedido.")


def pesquisar_varios_termos(pesquisa="", limit=500, registo=None):
    """Pesquisa termos distintos ou a lista geral e elimina duplicados."""
    termos = selecionar_termos(pesquisa.split(","))
    if registo is None:
        registo = []

    ofertas_unicas = {}

    for termo in termos or [None]:
        ofertas = consultar_termo(termo, limit, registo)

        for oferta in ofertas:
            ofertas_unicas[oferta["id"]] = oferta

    return list(ofertas_unicas.values())
