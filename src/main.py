# Executa o protótipo de recomendação com ofertas sintéticas ou reais do ITJobs.

import argparse

from requests import RequestException

from src.preparacao import carregar_ofertas, preparar_oferta
from src.filtros import filtrar_ofertas
from src.ranking_tfidf import ordenar_por_tfidf
from src.itjobs_api import pesquisar_ofertas
from src.normalizacao import normalizar_oferta


def main():
    """Executa a demonstração de TF-IDF no terminal."""
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--fonte",
        choices=["sintetica", "itjobs"],
        default="sintetica"
    )

    argumentos = parser.parse_args()

    # Obter e preparar as ofertas
    if argumentos.fonte == "itjobs":
        try:
            ofertas = [
                preparar_oferta(normalizar_oferta(oferta))
                for oferta in pesquisar_ofertas(limit=10)
            ]
        except (RequestException, ValueError, KeyError, TypeError):
            # A mensagem original do pedido pode incluir a chave no URL.
            parser.exit(1, "Não foi possível carregar as ofertas do ITJobs.\n")
    else:
        ofertas = carregar_ofertas()

    print(f"Fonte: {argumentos.fonte}")
    print(f"Ofertas carregadas: {len(ofertas)}")

    # Aplicar os filtros
    ofertas = filtrar_ofertas(
        ofertas,
        localizacao="Porto"
    )

    # Definir o perfil de pesquisa
    perfil = (
        "Estágio em desenvolvimento backend "
        "com C#, .NET, SQL e APIs REST"
    )

    # Ordenar por relevância
    resultados = ordenar_por_tfidf(
        ofertas, perfil, limite=5
    )

    print(f"Ofertas após filtragem: {len(ofertas)}")
    print(f"Perfil: {perfil}")
    print(f"Recomendações: {len(resultados)}")

    for posicao, oferta in enumerate(resultados, 1):
        print(
            f"{posicao}. {oferta['titulo']} "
            f"| {oferta['empresa']} "
            f"| Similaridade: {oferta['pontuacao']:.4f}"
        )


if __name__ == "__main__":
    main()
