# Protocolo de avaliação

Os rótulos são **preliminares e sujeitos à validação do estudante**. Foram
preparados antes de executar os rankings desta experiência, a partir dos títulos,
descrições e competências das 124 ofertas sintéticas. Não houve um avaliador
independente. Os perfis terminados em 1 usam palavras-chave e os terminados
em 2 exprimem o mesmo interesse em linguagem natural. Ver `perfis.csv`.

## Revisão dos rótulos

Abrir `rotulos_preliminares.csv` em UTF-8 com separador `;`. Cada linha
corresponde a uma oferta. Corrigir apenas as seis colunas B1 a D2.
O grau 2 indica correspondência direta, 1 uma função profissional próxima
e 0 uma função fora do objetivo. Uma tecnologia em comum, por si só, não
basta. Estágio e júnior têm o mesmo peso.

| Par | 2 — Muito relevante | 1 — Parcialmente relevante |
|---|---|---|
| B | Backend .NET e APIs REST | Desenvolvimento com FastAPI, Node.js ou Spring Boot |
| S | Análise de segurança ou SOC com SIEM | Técnico de cibersegurança sem foco em SIEM |
| D | Análise de dados com Pandas e SQL | Ciência ou engenharia de dados |

Para evitar enviesamento, rever os rótulos sem consultar as ordenações.
Guardar uma cópia dos ficheiros originais antes de repetir a experiência.
Os scripts substituem os CSV de resultados em cada execução.

## Reprodução

Na raiz do projeto, com o modelo já disponível localmente, usar PowerShell.

```powershell
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
.\.venv\Scripts\python.exe -m avaliacao.comparar
.\.venv\Scripts\python.exe -m avaliacao.comportamento
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

O primeiro script usa apenas o JSON local e produz `resultados.csv`.
Os dois métodos recebem as mesmas
124 ofertas, na mesma ordem, sem filtros ou planeamento, e o mesmo texto por
perfil. Precision@5 divide por cinco o número de graus positivos. nDCG@5
usa ganho 2 elevado ao grau menos 1 e desconto por log2 da posição mais 1.
O ideal usa os cinco maiores graus de todo o corpus. As médias dão o mesmo
peso aos seis perfis.

A carga do modelo é medida uma vez por processo e repetida na coluna
`carga_unica_modelo_s` como referência. Não somar essa coluna. Após uma
pesquisa de aquecimento por método, cada tempo médio inclui três execuções do
ranking completo, incluindo a vetorização das ofertas. O CSV regista os três
tempos e a ordenação da última execução. Os tempos dependem da máquina.

O segundo script gera `comportamento.csv`. Só as experiências de ampliação,
timeout e HTTP 401 simulam respostas do ITJobs. Os restantes cenários
inspecionam planos locais sem enviar pedidos. Uma contagem de recomendações
vazia indica que não houve execução do ranking.
