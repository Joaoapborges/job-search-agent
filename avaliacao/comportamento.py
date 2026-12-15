"""Experiências do agente, separadas da comparação dos rankings."""

from unittest.mock import patch

import requests

from avaliacao.comparar import guardar, ler
from src.agente import METODO_TFIDF, executar_pesquisa, planear


def simular(cenario, pedido, respostas):
    """Substitui apenas a consulta ao ITJobs e regista os pedidos efetuados."""
    with patch("src.itjobs_api.pesquisar_ofertas", side_effect=respostas) as pesquisar:
        resultados, estado = executar_pesquisa(pedido)
    termos = [c.kwargs["pesquisa"] or "lista geral" for c in pesquisar.call_args_list]
    return {
        "cenario": cenario, "origem": "ITJobs simulado",
        "pedidos": len(termos), "termos": " / ".join(termos),
        "estado": estado["estado"], "recomendacoes": len(resultados),
        "observacoes": " | ".join(estado["decisoes"])
    }


def avaliar_agente():
    """Exercita planeamento local, recuperação e identificação de áreas."""
    pedido = {
        "fonte": "ITJobs API", "metodo": METODO_TFIDF, "areas": ["Backend"],
        "filtros": {"localizacao": "Porto"}, "limite": 5
    }
    plano = planear(dict(pedido, competencias=["SQL", "SQL"]))
    linhas = [{
        "cenario": "Planeamento", "origem": "Regras locais", "pedidos": 0,
        "termos": plano["termos"], "estado": "Planeado", "recomendacoes": "",
        "observacoes": f"{plano['filtros']} | {plano['metodo']} | limite {plano['limite']}"
    }]
    oferta = {"id": 1, "title": "Backend Developer", "slug": "backend",
              "company": {"name": "Exemplo"}, "locations": [{"name": "Porto"}]}
    fora = dict(oferta, id=2, locations=[{"name": "Lisboa"}])
    resposta = requests.Response()
    resposta.status_code = 401
    linhas.extend([
        simular("Ampliação", pedido, [[fora], [fora, oferta]]),
        simular("Timeout", pedido, [requests.Timeout(), [oferta]]),
        simular("Chave inválida", pedido, [requests.HTTPError(response=resposta)])
    ])
    for perfil in ler("perfis.csv"):
        if perfil["tipo"] != "Linguagem natural":
            continue
        plano = planear(dict(pedido, modo="Texto livre", descricao=perfil["perfil"],
                             planeamento_semantico=True))
        valores = [f"{a['termo']} {a['pontuacao']:.4f}" for a in plano["areas_identificadas"]]
        linhas.append({
            "cenario": "Semântica " + perfil["id"], "origem": "Modelo local real",
            "pedidos": 0, "termos": plano["termos"], "estado": plano["recolha"],
            "recomendacoes": "", "observacoes": plano["decisao_semantica"] + " " + ", ".join(valores)
        })
    guardar("comportamento.csv", linhas)
    for linha in linhas:
        print(*linha.values())


if __name__ == "__main__":
    avaliar_agente()
