# Interface web para demonstrar a pesquisa e recomendação de ofertas.

import streamlit as st
import requests

from src.preparacao import carregar_ofertas, preparar_oferta
from src.itjobs_api import pesquisar_varios_termos
from src.normalizacao import normalizar_oferta
from src.filtros import filtrar_ofertas
from src.ranking_tfidf import ordenar_por_tfidf

st.set_page_config(
    page_title="Job Search Agent",
    layout="wide"
)

st.title("Job Search Agent")
st.caption("Pesquisa e recomendação de ofertas de emprego e estágio")

fonte = st.radio(
    "Fonte dos dados",
    ["Dados sintéticos", "ITJobs API"],
    horizontal=True
)

with st.form("pesquisa"):

    areas = st.pills(
        "Áreas de interesse",
        [
            "Backend", "Frontend", "Full Stack",
            "Software", "Cybersecurity", "Cloud",
            "DevOps", "QA", "Networking",
            "Data Science", "Artificial Intelligence",
            "IT Support"
        ],
        selection_mode="multi"
    )

    competencias = st.pills(
        "Competências do candidato",
        [
            "C#", ".NET", "Java", "Python",
            "JavaScript", "TypeScript", "SQL",
            "HTML", "CSS", "Vue", "React",
            "Angular", "Linux", "Docker",
            "Kubernetes", "Azure", "AWS", "Git"
        ],
        selection_mode="multi"
    )

    extras = st.text_input(
        "Outras competências (opcional)",
        placeholder="REST API, Cisco, Firewall..."
    )

    st.divider()
    st.subheader("Filtros:")

    col1, col2 = st.columns(2)

    with col1:
        localizacao = st.text_input(
            "Localização",
            placeholder="Ex.: Porto, Lisboa, Braga"
        )

        modalidade = st.selectbox(
            "Modalidade",
            ["Todas", "Presencial", "Híbrido", "Remoto"]
        )

    with col2:
        nivel = st.selectbox(
            "Senioridade",
            ["Todos", "Estágio", "Júnior", "Intermédio", "Sénior"]
        )

        limite_resultados = st.selectbox(
            "Número de recomendações",
            [5, 10, 20]
        )

    limite_api = 500

    if fonte == "ITJobs API":
        limite_api = st.selectbox(
            "Máximo de ofertas por termo",
            [50, 100, 250, 500],
            index=3
        )

    pesquisar = st.form_submit_button("Pesquisar ofertas")

if pesquisar:

    # Construir automaticamente o perfil para o TF-IDF
    perfil = " ".join(areas + competencias + [extras]).strip()

    if not perfil:
        st.warning("Seleciona pelo menos uma área ou competência.")
        st.stop()

    # Construir os termos de pesquisa para a API
    pesquisa = ", ".join(areas if areas else competencias)

    # Carregar e preparar as ofertas
    try:
        with st.spinner("A pesquisar e preparar ofertas..."):
            if fonte == "ITJobs API":
                ofertas = [
                    preparar_oferta(normalizar_oferta(oferta))
                    for oferta in pesquisar_varios_termos(
                        pesquisa=pesquisa,
                        limit=limite_api
                    )
                ]
            else:
                ofertas = carregar_ofertas()

    except (requests.RequestException, ValueError, KeyError, TypeError):
        st.error("Não foi possível carregar as ofertas.")
        st.stop()

    # Aplicar os filtros
    filtradas = filtrar_ofertas(
        ofertas,
        localizacao=localizacao.strip() or None,
        nivel=None if nivel == "Todos" else nivel,
        modalidade=None if modalidade == "Todas" else modalidade
    )

    # Ordenar por relevância
    resultados = ordenar_por_tfidf(
        filtradas,
        perfil,
        limite=limite_resultados
    )

    st.caption(f"Perfil analisado: {perfil}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Ofertas carregadas", len(ofertas))
    col2.metric("Ofertas filtradas", len(filtradas))
    col3.metric("Recomendações", len(resultados))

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
            st.write(f"Similaridade: {oferta['pontuacao']:.4f}")

            st.progress(oferta["pontuacao"])

            if oferta["url"]:
                st.link_button("Consultar oferta", oferta["url"])