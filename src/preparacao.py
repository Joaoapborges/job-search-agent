# Carrega as ofertas sintéticas e prepara o texto usado na pesquisa.

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO = BASE_DIR / "data" / "ofertas_sinteticas.json"


def limpar_texto(texto):
    """Remove espaços desnecessários de um texto."""
    return " ".join(texto.strip().split())


def preparar_oferta(oferta):
    """Prepara uma oferta para pesquisa e análise."""

    oferta_preparada = oferta.copy()

    # Limpar os campos de texto
    oferta_preparada["titulo"] = limpar_texto(oferta["titulo"])
    oferta_preparada["descricao"] = limpar_texto(oferta["descricao"])

    oferta_preparada["competencias"] = [
        limpar_texto(comp)
        for comp in oferta["competencias"]
    ]

    # Juntar os campos relevantes para a futura análise
    oferta_preparada["texto_pesquisa"] = " ".join([
        oferta_preparada["titulo"],
        oferta_preparada["descricao"],
        " ".join(oferta_preparada["competencias"])
    ])

    return oferta_preparada


def carregar_ofertas():
    """Carrega e prepara as ofertas guardadas em JSON."""

    with open(CAMINHO, "r", encoding="utf-8") as ficheiro:
        ofertas = json.load(ficheiro)

    return [preparar_oferta(oferta) for oferta in ofertas]


if __name__ == "__main__":
    ofertas = carregar_ofertas()

    print(f"Total de ofertas preparadas: {len(ofertas)}")

    primeira = ofertas[0]

    print(f"\nTítulo: {primeira['titulo']}")
    print(f"Texto para IA: {primeira['texto_pesquisa']}")
