"""Comparação independente dos rankings. Executar com python -m avaliacao.comparar."""

import csv
from collections import Counter
from math import log2
from pathlib import Path
from statistics import mean
from time import perf_counter

from src.preparacao import carregar_ofertas
from src.ranking_embeddings import carregar_modelo, ordenar_por_embeddings
from src.ranking_tfidf import ordenar_por_tfidf

PASTA = Path(__file__).parent
LIMITE = 5
REPETICOES = 3


def ler(nome):
    """Lê uma tabela editável com separador de ponto e vírgula."""
    with (PASTA / nome).open(encoding="utf-8-sig", newline="") as ficheiro:
        return list(csv.DictReader(ficheiro, delimiter=";"))


def guardar(nome, linhas):
    """Guarda os resultados com cabeçalho."""
    with (PASTA / nome).open("w", encoding="utf-8-sig", newline="") as ficheiro:
        escritor = csv.DictWriter(ficheiro, fieldnames=linhas[0], delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def ler_rotulos(ofertas, perfis):
    """Valida a cobertura do corpus antes de executar qualquer ranking."""
    linhas = ler("rotulos_preliminares.csv")
    if not ofertas or not perfis:
        raise ValueError("A avaliação precisa de pelo menos uma oferta e um perfil.")

    ids = {oferta["id"] for oferta in ofertas}
    if len(ids) != len(ofertas):
        raise ValueError("O corpus contém IDs de oferta duplicados.")

    contagens = Counter(linha.get("id") for linha in linhas)
    if any(not identificador for identificador in contagens):
        raise ValueError("O ficheiro de rótulos tem linhas sem ID de oferta.")
    duplicados = sorted(identificador for identificador, total in contagens.items() if total > 1)
    if duplicados:
        raise ValueError(f"IDs repetidos no ficheiro de rótulos: {', '.join(duplicados[:5])}.")

    em_falta = sorted(ids - contagens.keys())
    desconhecidos = sorted(contagens.keys() - ids)
    if em_falta or desconhecidos:
        raise ValueError(
            f"Rótulos incompletos para o corpus de {len(ids)} ofertas. "
            f"IDs em falta: {len(em_falta)}. IDs fora do corpus: {len(desconhecidos)}."
        )

    rotulos = {}
    for perfil in perfis:
        codigo = perfil["id"]
        if not codigo or codigo in rotulos:
            raise ValueError(f"ID de perfil vazio ou repetido: {codigo!r}.")
        valores = {}
        for linha in linhas:
            identificador = linha["id"]
            try:
                grau = int(linha.get(codigo) or "")
            except ValueError:
                grau = None
            if grau not in (0, 1, 2):
                raise ValueError(
                    f"Rótulo em falta ou inválido para {identificador}, perfil {codigo}. "
                    "Usa 0, 1 ou 2."
                )
            valores[identificador] = grau
        rotulos[codigo] = valores
    return rotulos


def dcg(valores):
    """Aplica ganho exponencial e desconto logarítmico às cinco posições."""
    return sum((2 ** valor - 1) / log2(posicao + 1)
               for posicao, valor in enumerate(valores[:LIMITE], 1))


def metricas(valores, corpus):
    """Conta vagas em falta como zero e calcula o ideal sobre todo o corpus."""
    precisao = sum(v > 0 for v in valores[:LIMITE]) / LIMITE
    ideal = dcg(sorted(corpus, reverse=True))
    return precisao, dcg(valores) / ideal if ideal else 0.0


def comparar():
    """Mede o ranking completo, sem recolha, filtros ou planeamento do agente."""
    ofertas = carregar_ofertas()
    perfis = ler("perfis.csv")
    rotulos = ler_rotulos(ofertas, perfis)
    metodos = [("TF-IDF", ordenar_por_tfidf), ("Embeddings", ordenar_por_embeddings)]

    inicio = perf_counter()
    carregar_modelo()
    carga = perf_counter() - inicio
    print(f"Carregamento do modelo: {carga:.3f} s")
    for _, ordenar in metodos:
        ordenar(ofertas, perfis[0]["perfil"], limite=LIMITE)

    linhas = []
    for indice, perfil in enumerate(perfis):
        codigo = perfil["id"]
        # Alternar o primeiro método entre perfis para reduzir efeitos da ordem.
        for nome, ordenar in (metodos if indice % 2 == 0 else reversed(metodos)):
            tempos = []
            for _ in range(REPETICOES):
                inicio = perf_counter()
                resultados = ordenar(ofertas, perfil["perfil"], limite=LIMITE)
                tempos.append((perf_counter() - inicio) * 1000)
            ids = [r["id"] for r in resultados]
            graus = [rotulos[codigo][i] for i in ids]
            precisao, ndcg = metricas(graus, rotulos[codigo].values())
            linha = {
                "perfil": codigo, "tipo": perfil["tipo"], "metodo": nome,
                "precision@5": precisao, "ndcg@5": round(ndcg, 6),
                "recomendacoes": len(ids), "media_ms": round(mean(tempos), 3),
                "tempos_ms": " ".join(f"{t:.3f}" for t in tempos),
                "ids": " ".join(ids), "rotulos_preliminares": " ".join(map(str, graus)),
                "carga_unica_modelo_s": round(carga, 3) if nome == "Embeddings" else ""
            }
            linhas.append(linha)
            print(codigo, nome, precisao, round(ndcg, 4), linha["media_ms"], ids, graus, flush=True)
    guardar("resultados.csv", linhas)
    for nome, _ in metodos:
        grupo = [l for l in linhas if l["metodo"] == nome]
        print(nome, {campo: round(mean(l[campo] for l in grupo), 5)
                     for campo in ("precision@5", "ndcg@5", "media_ms", "recomendacoes")})


if __name__ == "__main__":
    comparar()
