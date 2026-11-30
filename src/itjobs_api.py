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


def pesquisar_varios_termos(pesquisa="", limit=500):
    """Pesquisa vários termos e elimina ofertas duplicadas."""

    termos = [
        termo.strip()
        for termo in pesquisa.split(",")
        if termo.strip()
    ]

    if not termos:
        return pesquisar_ofertas(limit=limit)

    ofertas_unicas = {}

    for termo in termos:
        ofertas = pesquisar_ofertas(
            limit=limit,
            pesquisa=termo
        )

        for oferta in ofertas:
            ofertas_unicas[oferta["id"]] = oferta

    return list(ofertas_unicas.values())