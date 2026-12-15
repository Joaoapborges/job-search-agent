# Interface web para demonstrar a pesquisa e recomendação de ofertas.

import streamlit as st
from src.agente import executar_pesquisa
from src.memoria import (
    AREAS, COMPETENCIAS, OPCOES, carregar_preferencias,
    guardar_preferencias, limpar_memoria
)

st.set_page_config(
    page_title="Job Search Agent",
    layout="wide"
)

st.title("Job Search Agent")
st.caption("Pesquisa e recomendação de ofertas de emprego e estágio")

with st.sidebar:
    st.subheader("Memória local")
    st.write("A memória é comum a quem usa esta instalação. Não inclui campos de texto.")
    if st.button("Recuperar preferências"):
        guardadas = carregar_preferencias()
        if guardadas is None:
            st.warning("Não há preferências válidas guardadas.")
        else:
            # Preencher os controlos antes de o Streamlit os criar.
            st.session_state.update(guardadas.pop("filtros"))
            st.session_state.update(guardadas)
            for campo in ("descricao", "extras", "localizacao"):
                st.session_state[campo] = ""
            st.success("Preferências recuperadas. Volta a preencher os campos de texto.")
    if st.button("Limpar memória"):
        try:
            limpar_memoria()
            st.session_state["guardar"] = False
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

    guardar = st.checkbox(
        "Guardar preferências nesta instalação", key="guardar",
        help="Guarda as opções selecionadas num ficheiro local partilhado. "
             "Exclui descrição, outras competências e localização."
    )
    pesquisar = st.form_submit_button("Pesquisar ofertas")

if pesquisar:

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
        with st.spinner(f"A pesquisar ofertas e a aplicar {metodo}..."):
            resultados, estado = executar_pesquisa(preferencias)
    except ValueError as erro:
        st.warning(str(erro))
        st.stop()

    if guardar:
        try:
            guardar_preferencias(preferencias)
            st.success("Preferências guardadas sem campos de texto.")
        except (OSError, ValueError):
            st.warning("Não foi possível guardar as preferências.")

    with st.expander("Como o agente fez a pesquisa"):
        for numero, plano in enumerate(estado["plano"], 1):
            st.write(f"**Plano {numero}**")
            for area in plano["areas_identificadas"]:
                st.text(f"Área identificada: {area['termo']} · similaridade {area['pontuacao']:.4f}")
            st.text(plano["recolha"] + (f" — {plano['termos']}" if plano["termos"] else ""))
            for nome, valor in plano["filtros"].items():
                st.text(f"Filtrar por {nome}: {valor}")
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

    perfil = estado["plano"][0]["perfil"]
    st.text(f"Perfil analisado: {perfil}")
    st.caption(f"Método utilizado: {metodo}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Ofertas carregadas", estado["carregadas"])
    col2.metric("Ofertas filtradas", estado["filtradas"])
    col3.metric("Recomendações", estado["recomendadas"])

    st.subheader("Ofertas recomendadas")

    if fonte == "Dados sintéticos":
        st.info("Estas ofertas são fictícias.")

    if not resultados:
        st.warning("Não foram encontradas recomendações.")

    for posicao, oferta in enumerate(resultados, 1):
        with st.container(border=True):
            st.subheader(f"{posicao}. {oferta['titulo']}")
            st.write(f"Empresa: {oferta['empresa']}")
            st.write(f"Localização: {oferta['localizacao']}")
            st.write(f"Senioridade: {oferta['nivel']}")
            st.write(f"Modalidade: {oferta['modalidade']}")
            # Limitar eventuais desvios de arredondamento ao intervalo da barra.
            pontuacao = min(1.0, max(0.0, oferta["pontuacao"]))
            st.write(f"Similaridade: {pontuacao:.4f}")
            st.progress(pontuacao)

            if oferta["url"]:
                st.link_button("Consultar oferta", oferta["url"])
