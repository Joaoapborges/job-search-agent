# Converte ofertas do ITJobs para o formato do projeto e retira o HTML das descrições.

from html.parser import HTMLParser
import re


MODALIDADES = {
    0: "Presencial",
    1: "Remoto",
    2: "Híbrido"
}


class ExtratorTexto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.partes = []

    def handle_data(self, data):
        self.partes.append(data)


def remover_html(texto):
    extrator = ExtratorTexto()
    extrator.feed(texto)
    return " ".join(" ".join(extrator.partes).split())



def identificar_nivel(titulo, descricao=""):
    """Identifica a senioridade através de palavras-chave."""

    padroes = {
        "Estágio": r"\b(estágio|estagio|internship|intern|trainee)\b",
        "Júnior": r"\b(júnior|junior)\b",
        "Intermédio": r"\b(mid-level|mid level|pleno|intermédio)\b",
        "Sénior": r"\b(sénior|senior)\b"
    }

    # Procurar no título
    for nivel, padrao in padroes.items():
        if re.search(padrao, titulo, re.IGNORECASE):
            return nivel

    # Procurar indicações explícitas na descrição
    for nivel, padrao in padroes.items():
        if re.search(
            r"\b(senioridade|seniority)\s*:\s*" + padrao,
            descricao,
            re.IGNORECASE
        ):
            return nivel

    return "Desconhecido"


def normalizar_oferta(oferta):
    localizacoes = [
        local["name"]
        for local in oferta.get("locations", [])
    ]

    descricao = remover_html(oferta.get("body") or "")

    return {
        "id": f"ITJ-{oferta['id']}",
        "titulo": oferta["title"],
        "empresa": oferta["company"]["name"],
        "localizacao": ", ".join(localizacoes),
        "modalidade": MODALIDADES.get(
            oferta.get("workModel"), "Desconhecida"
        ),
        "nivel": identificar_nivel(oferta["title"], descricao),
        "descricao": descricao,
        "competencias": [],
        "fonte": "itjobs",
        "url": (
            f"https://www.itjobs.pt/oferta/"
            f"{oferta['id']}/{oferta['slug']}"
        )
    }