# Consulta a API do ITJobs para obter uma lista de ofertas.

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.itjobs.pt/job/list.json"


def pesquisar_ofertas(limit=10):
    api_key = os.getenv("ITJOBS_API_KEY")

    if not api_key:
        raise ValueError("API Key do ITJobs não configurada.")

    parametros = {
        "api_key": api_key,
        "limit": limit
    }

    cabecalhos = {
        "Accept": "application/json",
        "User-Agent": "JobSearchAgent/1.0"
    }

    resposta = requests.get(
        API_URL,
        params=parametros,
        headers=cabecalhos,
        timeout=15
    )

    resposta.raise_for_status()

    return resposta.json()["results"]