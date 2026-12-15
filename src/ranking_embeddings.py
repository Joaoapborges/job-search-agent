
# Ordena as ofertas por similaridade semântica usando embeddings.

from functools import lru_cache

from sklearn.metrics.pairwise import cosine_similarity

from src.preparacao import carregar_ofertas
from src.filtros import filtrar_ofertas


NOME_MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def carregar_modelo():
    """Carrega o modelo de embeddings apenas uma vez."""

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(NOME_MODELO)


def ordenar_por_embeddings(ofertas, perfil, limite=5):
    """Ordena as ofertas pela similaridade semântica com o perfil."""

    if not ofertas or not perfil.strip() or limite <= 0:
        return []

    # Mesmo um texto vazio pode gerar um vetor com similaridade positiva.
    ofertas = [
        oferta for oferta in ofertas
        if oferta["texto_pesquisa"].strip()
    ]
    if not ofertas:
        return []

    modelo = carregar_modelo()

    # Obter o texto de cada oferta
    textos = [
        oferta["texto_pesquisa"]
        for oferta in ofertas
    ]

    # Converter os textos em embeddings
    vetores_ofertas = modelo.encode(textos)
    vetor_perfil = modelo.encode([perfil])

    # Calcular a similaridade do cosseno
    pontuacoes = cosine_similarity(
        vetor_perfil, vetores_ofertas
    ).flatten()

    # Ordenar as ofertas por relevância
    indices = sorted(
        range(len(ofertas)),
        key=lambda i: pontuacoes[i],
        reverse=True
    )

    resultados = []

    for i in indices:
        if pontuacoes[i] <= 0:
            continue

        resultado = ofertas[i].copy()
        resultado["pontuacao"] = float(pontuacoes[i])
        resultados.append(resultado)

        if len(resultados) >= limite:
            break

    return resultados


if __name__ == "__main__":
    ofertas = carregar_ofertas()

    ofertas = filtrar_ofertas(
        ofertas,
        localizacao="Porto"
    )

    perfil = (
        "Estágio em desenvolvimento backend "
        "com C#, .NET, SQL e APIs REST"
    )

    resultados = ordenar_por_embeddings(
        ofertas, perfil, limite=5
    )

    print(f"Ofertas analisadas: {len(ofertas)}")
    print(f"Recomendações: {len(resultados)}")

    for posicao, oferta in enumerate(resultados, 1):
        print(
            f"{posicao}. {oferta['titulo']} "
            f"| Similaridade: {oferta['pontuacao']:.4f}"
        )
