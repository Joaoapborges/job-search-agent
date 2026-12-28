# Verifica o corpus sintético, os identificadores e os campos obrigatórios.

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO = BASE_DIR / "data" / "ofertas_sinteticas.json"

CAMPOS_OBRIGATORIOS = {
    "id", "titulo", "empresa", "localizacao",
    "modalidade", "nivel", "descricao",
    "competencias", "fonte", "url"
}


def validar_ofertas():
    with open(CAMINHO, "r", encoding="utf-8") as ficheiro:
        ofertas = json.load(ficheiro)

    erros = []
    ids = set()

    if not isinstance(ofertas, list) or not ofertas:
        print("O JSON deve conter uma lista com pelo menos uma oferta.")
        return False

    for numero, oferta in enumerate(ofertas, start=1):
        if not isinstance(oferta, dict):
            erros.append(f"Oferta {numero}: esperava-se um objeto JSON.")
            continue

        campos_falta = CAMPOS_OBRIGATORIOS - oferta.keys()

        if campos_falta:
            erros.append(f"Oferta {numero}: campos em falta: {campos_falta}")
            continue

        identificador = oferta["id"]
        if not isinstance(identificador, str) or not identificador.strip():
            erros.append(f"Oferta {numero}: ID vazio ou inválido.")
            continue
        if identificador in ids:
            erros.append(f"ID duplicado: {identificador}")
        ids.add(identificador)

        if not isinstance(oferta["competencias"], list) or not oferta["competencias"]:
            erros.append(f"Competências inválidas: {oferta['id']}")

        if oferta["fonte"] != "sintetica":
            erros.append(f"Fonte inválida: {oferta['id']}")

        for campo in ["titulo", "empresa", "localizacao", "descricao"]:
            if not isinstance(oferta[campo], str) or not oferta[campo].strip():
                erros.append(f"Campo vazio ou inválido: {oferta['id']} - {campo}")

    if erros:
        print("Foram encontrados erros:")
        for erro in erros:
            print(f"- {erro}")
    else:
        print("Validação concluída com sucesso!")
        print(f"Total de ofertas: {len(ofertas)}")
        print("IDs únicos: OK")
        print("Campos obrigatórios: OK")
        print("Competências e fontes: OK")

    return len(erros) == 0


if __name__ == "__main__":
    if not validar_ofertas():
        raise SystemExit(1)
