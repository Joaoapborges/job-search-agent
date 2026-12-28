# Interface web para demonstrar a pesquisa e recomendação de ofertas.

import streamlit as st
from src.agente import COMPARAR, METODOS, executar_pesquisa
from src.memoria import (
    AREAS, COMPETENCIAS, OPCOES, carregar_preferencias,
    guardar_preferencias, limpar_memoria
)


def apresentar_oferta(posicao, oferta):
    """Mostra um cartão com a similaridade na escala fixa de 0 a 1."""
    with st.container(border=True):
        st.subheader(f"{posicao}. {oferta['titulo']}")
        st.text(f"Empresa: {oferta['empresa']}\nLocalização: {oferta['localizacao']}\n"
                f"Senioridade: {oferta['nivel']}\nModalidade: {oferta['modalidade']}")
        pontos = oferta["pontuacao"]
        st.progress(min(1.0, max(0.0, pontos)), text=f"Similaridade: {pontos:.4f}")
        if oferta["url"]:
            st.link_button("Consultar oferta", oferta["url"])


st.set_page_config(
    page_title="Job Search Agent",
    layout="wide"
)

st.title("Job Search Agent")
st.caption("Pesquisa e recomendação de ofertas de emprego e estágio")

with st.sidebar:
    st.subheader("Memória local")
    st.write("A memória é comum a quem usa esta instalação. Não inclui campos de texto.")
    if "memoria_carregada" not in st.session_state:
        guardadas = carregar_preferencias()
        if guardadas:
            st.session_state.update(guardadas.pop("filtros"))
            st.session_state.update(guardadas)
        st.session_state["memoria_carregada"] = True

    if st.button("Limpar preferências"):
        try:
            limpar_memoria()
            st.success("Memória local limpa.")
        except OSError:
            st.error("Não foi possível limpar a memória.")

fonte = st.radio("Fonte dos dados", OPCOES["fonte"], horizontal=True, key="fonte")
modo = st.radio("Introdução do perfil", OPCOES["modo"], horizontal=True, key="modo")

with st.form("pesquisa"):

    areas, competencias = [], []
    extras = descricao = ""
    planeamento_semantico = False
    if modo == "Texto livre":
        descricao = st.text_area("Descrição do perfil", key="descricao",
                                 placeholder="Procuro um estágio em software. Conheço Python e C#.")
        if fonte == "ITJobs API":
            planeamento_semantico = st.checkbox(
                "Ativar planeamento semântico", key="planeamento_semantico",
                help="Usa o modelo de embeddings para escolher até três áreas, mesmo "
                     "com TF-IDF. Sem esta opção, o agente consulta a lista geral."
            )
    else:
        areas = st.pills("Áreas de interesse", AREAS, selection_mode="multi", key="areas")
        competencias = st.pills("Competências do candidato", COMPETENCIAS,
                                selection_mode="multi", key="competencias")
        extras = st.text_input("Outras competências (opcional)", key="extras",
                               placeholder="REST API, Cisco, Firewall...")
        if fonte == "ITJobs API":
            st.info("Até 5 termos distintos, alternando áreas e competências. "
                    "Todas as escolhas contam para a recomendação.")

    st.divider()
    st.subheader("Filtros:")

    col1, col2 = st.columns(2)

    with col1:
        localizacao = st.text_input(
            "Localização", key="localizacao",
            placeholder="Ex.: Porto, Lisboa, Braga"
        )

        modalidade = st.selectbox(
            "Modalidade",
            OPCOES["modalidade"], key="modalidade"
        )

    with col2:
        nivel = st.selectbox(
            "Senioridade",
            OPCOES["nivel"], key="nivel"
        )

        limite_resultados = st.selectbox(
            "Número de recomendações",
            OPCOES["limite"], key="limite"
        )

    limite_api = 500

    if fonte == "ITJobs API":
        st.session_state.setdefault("limite_api", 500)
        limite_api = st.selectbox(
            "Máximo de ofertas por termo",
            OPCOES["limite_api"], key="limite_api"
        )

    metodo = st.radio(
        "Método de recomendação",
        OPCOES["metodo"], key="metodo",
        horizontal=True
    )

    pesquisar = st.form_submit_button("Pesquisar ofertas")

if pesquisar:

    comparar = metodo == COMPARAR
    preferencias = {
        "fonte": fonte,
        "modo": modo,
        "descricao": descricao,
        "planeamento_semantico": planeamento_semantico,
        "areas": areas,
        "competencias": competencias,
        "extras": extras,
        "filtros": {
            "localizacao": localizacao.strip(),
            "nivel": None if nivel == "Todos" else nivel,
            "modalidade": None if modalidade == "Todas" else modalidade
        },
        "metodo": metodo,
        "limite": limite_resultados,
        "limite_api": limite_api
    }

    try:
        with st.spinner("A pesquisar e a ordenar ofertas..."):
            resultados, estado = executar_pesquisa(preferencias)
    except ValueError as erro:
        st.warning(str(erro))
        st.stop()

    with st.expander("Como o agente fez a pesquisa"):
        for numero, plano in enumerate(estado["plano"], 1):
            st.write(f"**Plano {numero}**")
            for area in plano["areas_identificadas"]:
                st.text(f"Área identificada: {area['termo']} · similaridade {area['pontuacao']:.4f}")
            st.text(plano["recolha"] + (f" — {plano['termos']}" if plano["termos"] else ""))
            for nome, valor in plano["filtros"].items():
                st.text(f"Filtrar por {nome}: {valor}")
            if comparar:
                st.text("Ordenar as mesmas ofertas filtradas com TF-IDF e embeddings "
                        f"e apresentar até {limite_resultados} ofertas por método.")
            else:
                st.text(f"Ordenar por {metodo} e apresentar até {limite_resultados} ofertas")
        st.write("**Ferramentas executadas**")
        st.text(" → ".join(estado["ferramentas"]))
        st.write("**Decisões e tentativas**")
        for decisao in estado["decisoes"]:
            st.text(decisao)
        st.text(f"Etapa: {estado['etapa']} | Estado: {estado['estado']}")

    if "erro" in estado:
        st.error(estado["erro"])
        st.stop()

    if estado["estado"] != "Erro":
        try:
            guardar_preferencias(preferencias)
            st.caption("Preferências guardadas automaticamente nesta instalação.")
        except (OSError, ValueError):
            st.warning("Não foi possível guardar as preferências.")

    perfil = estado["plano"][0]["perfil"]
    st.text(f"Perfil analisado: {perfil}")
    st.caption(f"Método utilizado: {metodo}")

    metricas = st.columns(2 if comparar else 3)

    metricas[0].metric("Ofertas carregadas", estado["carregadas"])
    metricas[1].metric("Ofertas analisadas por ambos" if comparar else "Ofertas filtradas", estado["filtradas"])
    if not comparar:
        metricas[2].metric("Recomendações", estado["recomendadas"])

    st.subheader("Ofertas recomendadas")

    if fonte == "Dados sintéticos":
        st.info("Estas ofertas são fictícias.")

    if comparar:
        st.info("Compara a posição das ofertas em cada lista. As pontuações de "
                "similaridade dos dois métodos não são diretamente comparáveis e não representam probabilidades.")
        for coluna, nome in zip(st.columns(2), METODOS):
            with coluna:
                st.subheader(nome)
                if nome in estado["erros"]:
                    st.error(estado["erros"][nome])
                else:
                    st.caption(f"Recomendações: {estado['recomendadas'][nome]}")
        # Cada par partilha uma linha, mesmo quando só há cartão de um lado.
        for indice in range(max(len(resultados[nome]) for nome in METODOS)):
            for coluna, nome in zip(st.columns(2), METODOS):
                if indice < len(resultados[nome]):
                    with coluna:
                        apresentar_oferta(indice + 1, resultados[nome][indice])
    else:
        if not resultados:
            st.warning("Não foram encontradas recomendações.")
        for posicao, oferta in enumerate(resultados, 1):
            apresentar_oferta(posicao, oferta)
