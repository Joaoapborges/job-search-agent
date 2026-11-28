# Acrescenta ofertas sintéticas ao ficheiro JSON até perfazer 40 ofertas.

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO = BASE_DIR / "data" / "ofertas_sinteticas.json"

#dicionario perfis
PERFIS = {
    "Desenvolvimento": [
        ("Backend Developer", ["C#", ".NET", "SQL", "REST API"]),
        ("Frontend Developer", ["JavaScript", "Vue", "HTML", "CSS"]),
        ("Python Developer", ["Python", "FastAPI", "SQL"]),
        ("Full Stack Developer", ["React", "Node.js", "PostgreSQL"]),
        ("Mobile Developer", ["Kotlin", "Android", "Git"]),
        ("Software Engineer", ["Java", "Spring Boot", "Docker"])
    ],
    "Cibersegurança": [
        ("Security Analyst", ["SIEM", "Redes", "Linux"]),
        ("SOC Analyst", ["Monitorização", "Logs", "SIEM"]),
        ("Cybersecurity Technician", ["Firewalls", "Vulnerabilidades"]),
    ],
    "Dados e IA": [
        ("Data Analyst", ["Python", "Pandas", "SQL"]),
        ("Data Scientist", ["Python", "Machine Learning"]),
        ("Data Engineer", ["SQL", "ETL", "Python"])
    ],
    "QA e Testes": [
        ("QA Tester", ["Testes Manuais", "Jira"]),
        ("QA Automation Engineer", ["Selenium", "Python"]),
        ("Software Tester", ["Testes de API", "Postman"])
    ],
    "Redes e Sistemas": [
        ("Network Technician", ["Cisco", "TCP/IP", "VLAN"]),
        ("System Administrator", ["Linux", "Windows Server"]),
        ("Cloud Engineer", ["Azure", "Docker", "Linux"])
    ],
    "Outras Áreas": [
        ("Marketing Assistant", ["Marketing", "Redes Sociais"]),
        ("Accounting Assistant", ["Contabilidade", "Excel"])
    ]
}



def gerar_ofertas():
    # Preservar as ofertas já existentes
    with open(CAMINHO, "r", encoding="utf-8") as ficheiro:
        ofertas = json.load(ficheiro)

    ids = {oferta["id"] for oferta in ofertas}
    localizacoes = ["Porto", "Gaia", "Maia", "Matosinhos", "Lisboa"]
    modalidades = ["Presencial", "Híbrido", "Remoto"]

    numero = 1

    for nivel in ["Estágio", "Júnior"]:
        for area, perfis in PERFIS.items():
            for titulo, competencias in perfis:
                if len(ofertas) >= 40:
                    break

                # Encontrar um ID ainda não utilizado
                while f"SYN-{numero:03d}" in ids:
                    numero += 1

                novo_id = f"SYN-{numero:03d}"

                oferta = {
                    "id": novo_id,
                    "titulo": f"{nivel} - {titulo}",
                    "empresa": f"Empresa Fictícia {numero}",
                    "localizacao": localizacoes[numero % len(localizacoes)],
                    "modalidade": modalidades[numero % len(modalidades)],
                    "nivel": nivel,
                    "descricao": (
                        f"Oportunidade na área de {area}. "
                        f"Procuramos conhecimentos em "
                        f"{', '.join(competencias)}."
                    ),
                    "competencias": competencias,
                    "fonte": "sintetica",
                    "url": None
                }

                ofertas.append(oferta)
                ids.add(novo_id)
                numero += 1

    with open(CAMINHO, "w", encoding="utf-8") as ficheiro:
        json.dump(ofertas, ficheiro, ensure_ascii=False, indent=2)

    print(f"Total de ofertas: {len(ofertas)}")


if __name__ == "__main__":
    gerar_ofertas()
