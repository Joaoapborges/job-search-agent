# Ordena as ofertas por relevância para um perfil usando TF-IDF e similaridade do cosseno.

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.preparacao import carregar_ofertas
from src.filtros import filtrar_ofertas


def ordenar_por_tfidf(ofertas, perfil, limite=5):
    """Ordena as ofertas pela similaridade com o perfil."""

    if not ofertas or not perfil.strip() or limite <= 0:
        return []

    # Obter o texto de cada oferta
    textos = [
        oferta["texto_pesquisa"]
        for oferta in ofertas
    ]

    # Criar o modelo TF-IDF
    vectorizer = TfidfVectorizer(
        strip_accents="unicode",
        token_pattern=r"(?u)(?<!\w)[\w.+#-]+(?!\w)"
    )

    # Transformar as ofertas em vetores
    matriz_ofertas = vectorizer.fit_transform(textos)

    # Transformar o perfil usando o mesmo vocabulário
    vetor_perfil = vectorizer.transform([perfil])

    # Calcular similaridade entre perfil e ofertas
    pontuacoes = cosine_similarity(
        vetor_perfil, matriz_ofertas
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

    # Reutilizar os filtros do Dia 21
    ofertas = filtrar_ofertas(
        ofertas,
        localizacao="Porto"
    )

    perfil = (
        "Estágio em desenvolvimento backend "
        "com C#, .NET, SQL e APIs REST"
    )

    resultados = ordenar_por_tfidf(
        ofertas, perfil, limite=5
    )

    print(f"Ofertas analisadas: {len(ofertas)}")
    print(f"Resultados relevantes: {len(resultados)}")

    for posicao, oferta in enumerate(resultados, 1):
        print(
            f"{posicao}. {oferta['titulo']} "
            f"| Similaridade: {oferta['pontuacao']:.4f}"
        )
