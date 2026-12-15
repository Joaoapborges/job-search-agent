"""Identifica áreas profissionais para a pesquisa no ITJobs."""

from functools import lru_cache


# Ponto de partida heurístico para excluir associações fracas.
LIMIAR = 0.45

# Termo de pesquisa, descrição em português e descrição em inglês.
AREAS = [
    ("Backend", "Desenvolvimento de software no servidor, APIs e bases de dados.",
     "Backend software development, server APIs and databases."),
    ("Frontend", "Desenvolvimento de interfaces web com HTML, CSS e JavaScript.",
     "Frontend development of web interfaces with HTML, CSS and JavaScript."),
    ("Full Stack", "Desenvolvimento de aplicações web no cliente e no servidor.",
     "Full stack web development across frontend and backend."),
    ("Mobile", "Desenvolvimento de aplicações móveis para Android e iOS.",
     "Mobile application development for Android and iOS."),
    ("Cybersecurity", "Cibersegurança, proteção de redes e análise de incidentes de segurança.",
     "Cybersecurity, network protection and security incident analysis."),
    ("Cloud", "Infraestruturas e serviços na nuvem com AWS, Azure ou Google Cloud.",
     "Cloud infrastructure and services on AWS, Azure or Google Cloud."),
    ("DevOps", "DevOps, integração contínua, entrega de software e gestão de contentores.",
     "DevOps, continuous integration, software delivery and containers."),
    ("QA", "Testes de software, validação e garantia de qualidade.",
     "QA, software testing, validation and quality assurance."),
    ("Networking", "Administração de redes de computadores, routers e protocolos.",
     "Computer networking, routers and network protocols."),
    ("Data Science", "Ciência de dados, análise estatística e modelos preditivos.",
     "Data science, statistical analysis and predictive modelling."),
    ("Artificial Intelligence", "Inteligência artificial, aprendizagem automática e redes neuronais.",
     "Artificial intelligence, machine learning and neural networks."),
    ("IT Support", "Suporte informático, assistência a utilizadores e resolução de avarias.",
     "IT support, help desk and troubleshooting."),
    ("Robotics", "Robótica, programação de robôs, sensores e controlo de movimento.",
     "Robotics, robot programming, sensors and motion control."),
    ("Automation", "Automação industrial, automatização de processos e programação de autómatos.",
     "Industrial automation, process automation and PLC programming."),
    ("Embedded Systems", "Sistemas embebidos, microcontroladores e desenvolvimento de firmware.",
     "Embedded systems, microcontrollers and firmware development.")
]


@lru_cache(maxsize=1)
def vetores_areas(modelo):
    """Calcula uma vez os vetores das descrições fixas para o modelo em uso."""
    textos = [texto for _, portugues, ingles in AREAS for texto in (portugues, ingles)]
    return modelo.encode(textos)


def identificar_areas(perfil, limiar=LIMIAR):
    """Devolve até três termos por ordem decrescente de similaridade."""
    if not perfil.strip():
        return []

    from sklearn.metrics.pairwise import cosine_similarity
    from src.ranking_embeddings import carregar_modelo

    modelo = carregar_modelo()
    pontuacoes = cosine_similarity(modelo.encode([perfil]), vetores_areas(modelo))[0]
    selecionadas = []
    for i, (termo, _, _) in enumerate(AREAS):
        # Cada área tem dois vetores consecutivos. Basta uma boa correspondência.
        valor = max(pontuacoes[2 * i], pontuacoes[2 * i + 1])
        if valor >= limiar:
            selecionadas.append({"termo": termo, "pontuacao": float(valor)})

    selecionadas.sort(key=lambda area: area["pontuacao"], reverse=True)
    return selecionadas[:3]
