# Filtra as ofertas por localização, nível e modalidade de trabalho.

from src.preparacao import carregar_ofertas


def filtrar_ofertas(ofertas, localizacao=None, nivel=None, modalidade=None):
    """Filtra ofertas de acordo com as preferências do utilizador."""

    resultado = []

    for oferta in ofertas:

        # Filtrar por localização, incluindo ofertas com várias localizações
        if localizacao:
            locais = [
                local.strip().casefold()
                for local in oferta["localizacao"].split(",")
            ]

            if localizacao.strip().casefold() not in locais:
                continue

        # Filtrar por nível
        if nivel and oferta["nivel"].casefold() != nivel.strip().casefold():
            continue

        # Filtrar por modalidade
        if modalidade and oferta["modalidade"].casefold() != modalidade.strip().casefold():
            continue

        # A oferta cumpre todos os filtros
        resultado.append(oferta)

    return resultado


if __name__ == "__main__":
    ofertas = carregar_ofertas()

    print(f"Total de ofertas disponíveis: {len(ofertas)}")

    # Exemplo 1: ofertas do Porto
    ofertas_porto = filtrar_ofertas(ofertas, localizacao="Porto")
    print(f"\nOfertas no Porto: {len(ofertas_porto)}")

    # Exemplo 2: estágios
    estagios = filtrar_ofertas(ofertas, nivel="Estágio")
    print(f"Ofertas de estágio: {len(estagios)}")

    # Exemplo 3: combinar vários filtros
    resultados = filtrar_ofertas(
        ofertas,
        localizacao="Porto",
        nivel="Estágio"
    )

    print(f"\nEstágios no Porto: {len(resultados)}")

    for oferta in resultados:
        print(
            f"- {oferta['titulo']} | "
            f"{oferta['localizacao']} | "
            f"{oferta['modalidade']}"
        )
