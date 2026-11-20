
import json
from pathlib import Path

# Caminho para o ficheiro JSON
BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO = BASE_DIR / "data" / "ofertas_sinteticas.json"

# Ler as ofertas
with open(CAMINHO, "r", encoding="utf-8") as ficheiro:
    ofertas = json.load(ficheiro)

# Mostrar resultados
print(f"Total de ofertas: {len(ofertas)}")

for oferta in ofertas:
    print(f"{oferta['id']} - {oferta['titulo']}")
