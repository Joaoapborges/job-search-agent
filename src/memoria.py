"""Memória local das opções estruturadas da última pesquisa guardada."""

import json
from pathlib import Path

from src.agente import METODO_EMBEDDINGS, METODO_TFIDF


FICHEIRO = Path(__file__).resolve().parents[1] / "data" / "memoria.json"
AREAS = [
    "Backend", "Frontend", "Full Stack", "Software", "Cybersecurity",
    "Cloud", "DevOps", "QA", "Networking", "Data Science",
    "Artificial Intelligence", "IT Support"
]
COMPETENCIAS = [
    "C#", ".NET", "Java", "Python", "JavaScript", "TypeScript", "SQL",
    "HTML", "CSS", "Vue", "React", "Angular", "Linux", "Docker",
    "Kubernetes", "Azure", "AWS", "Git"
]
OPCOES = {
    "fonte": ["Dados sintéticos", "ITJobs API"],
    "modo": ["Seleção manual", "Texto livre"],
    "planeamento_semantico": [False, True],
    "metodo": [METODO_TFIDF, METODO_EMBEDDINGS],
    "limite": [5, 10, 20],
    "limite_api": [50, 100, 250, 500],
    "nivel": ["Todos", "Estágio", "Júnior", "Intermédio", "Sénior"],
    "modalidade": ["Todas", "Presencial", "Híbrido", "Remoto"]
}


def opcoes_seguras(preferencias):
    """Aceita apenas valores das listas da interface, nunca texto arbitrário."""
    filtros = preferencias.get("filtros", {})
    dados = {}
    for nome, opcoes in OPCOES.items():
        if nome in ("nivel", "modalidade"):
            valor = filtros.get(nome) or opcoes[0]
        else:
            valor = preferencias.get(nome, 500 if nome == "limite_api" else opcoes[0])
        if valor not in opcoes or type(valor) is not type(opcoes[0]):
            raise ValueError("Opção inválida")
        dados[nome] = valor

    for nome, opcoes in (("areas", AREAS), ("competencias", COMPETENCIAS)):
        valores = preferencias.get(nome, [])
        if not isinstance(valores, list) or any(v not in opcoes for v in valores):
            raise ValueError("Seleção inválida")
        dados[nome] = valores

    dados["filtros"] = {
        "nivel": dados.pop("nivel"), "modalidade": dados.pop("modalidade")
    }
    return dados


def guardar_preferencias(preferencias):
    """Guarda apenas as opções permitidas, sem resultados nem credenciais."""
    dados = opcoes_seguras(preferencias)
    FICHEIRO.parent.mkdir(parents=True, exist_ok=True)
    FICHEIRO.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def carregar_preferencias():
    """Ignora memória inexistente, ilegível ou com estrutura inválida."""
    try:
        dados = json.loads(FICHEIRO.read_text(encoding="utf-8"))
        if not isinstance(dados, dict) or "fonte" not in dados:
            return None
        return opcoes_seguras(dados)
    except (OSError, ValueError, AttributeError, RecursionError):
        return None


def limpar_memoria():
    """Apaga o ficheiro se existir."""
    FICHEIRO.unlink(missing_ok=True)
