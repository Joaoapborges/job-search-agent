# Job Search Agent

Projeto académico da unidade curricular de Inteligência Artificial da Licenciatura em Engenharia Informática do ISLA Gaia. O agente pesquisa ofertas de emprego e estágio e ordena-as de acordo com o perfil do candidato.

## Instalação no Windows

O projeto foi testado com Python 3.13. Na raiz do projeto, abrir o PowerShell e executar os seguintes comandos. Não é necessário ativar o ambiente virtual.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

As 124 ofertas sintéticas já estão incluídas em `data/ofertas_sinteticas.json`. Para a demonstração com TF-IDF e dados sintéticos, basta instalar as dependências.

### Configuração opcional

- **ITJobs** — para consultar ofertas reais, criar um ficheiro `.env` na raiz e definir a variável `ITJOBS_API_KEY` com a chave pessoal. Não incluir a chave no código, em capturas de ecrã nem em registos de pedidos HTTP.
- **Embeddings** — a primeira utilização do planeamento semântico ou da ordenação por embeddings pode exigir Internet para descarregar o modelo `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. O carregamento inicial pode demorar. O agente reutiliza o modelo no mesmo processo.

## Executar a aplicação

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
```

Abrir o endereço local indicado pelo Streamlit. Para terminar, premir Ctrl+C no terminal.

### Demonstração com dados sintéticos

1. Escolher **Dados sintéticos** e **Seleção manual**.
2. Selecionar **Backend** e **SQL**, introduzir **Porto** na localização e manter os restantes filtros nos valores iniciais.
3. Escolher cinco recomendações e **TF-IDF**. Premir **Pesquisar ofertas**.
4. Abrir **Como o agente fez a pesquisa** para consultar o plano, as ferramentas, as tentativas e as decisões. O limite é um máximo. Podem surgir menos ofertas se a similaridade for nula ou negativa.
5. Para experimentar **Texto livre**, descrever os interesses profissionais e escolher o método de ordenação. Por exemplo, «Quero analisar dados com Python e Pandas e consultar bases de dados através de SQL.»

### Como funciona o agente

O agente usa regras explícitas. O planeamento escolhe como recolher as ofertas. A ordenação determina quais das ofertas filtradas são mais semelhantes ao perfil.

- **Pesquisa manual no ITJobs** — alterna áreas e competências selecionadas até cinco termos distintos. As competências adicionais em texto livre contam para a ordenação. O agente elimina ofertas duplicadas pelo identificador.
- **Texto livre no ITJobs** — por predefinição, consulta a lista geral. O planeamento semântico opcional compara o perfil com descrições de 15 áreas em português e inglês. Seleciona até três termos com similaridade de pelo menos 0,45. Este limiar é heurístico. Se o modelo falhar ou nenhuma área atingir o limiar, consulta a lista geral.
- **Filtragem e ordenação** — aplica localização, senioridade e modalidade. TF-IDF usa correspondências lexicais e os embeddings representam a proximidade semântica. Ambos usam similaridade do cosseno. As pontuações não são probabilidades.
- **Recuperação** — se a pesquisa por termos não produzir recomendações, consulta uma vez a lista geral mantendo os filtros. Repete uma vez o pedido afetado por uma falha temporária. Perante HTTP 401 ou 403 interrompe a pesquisa. Uma falha na ordenação por embeddings permite ao utilizador escolher TF-IDF numa nova pesquisa.
- **Memória automática** — guarda as escolhas estruturadas em `data/memoria.json`. A aplicação recupera as preferências ao iniciar e a barra lateral permite apagá-las. A localização, a descrição, os campos de texto livre e a chave ficam excluídos. O ficheiro é partilhado por quem usa a instalação e está em texto simples. O Git ignora este ficheiro e o `.env`. Ao partilhar uma cópia da pasta, excluir ambos e a pasta `.venv`.

## Testes e validação

```powershell
.\.venv\Scripts\python.exe -m src.validar_dados
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
```

Os testes usam `unittest`, simulam o acesso ao ITJobs e o modelo de embeddings e exercitam a interface com o AppTest do Streamlit. Não precisam de uma chave válida.

## Reproduzir a comparação do relatório

O TF-IDF e os embeddings ordenam as mesmas [124 ofertas sintéticas](data/ofertas_sinteticas.json) para cada um dos [seis perfis](avaliacao/perfis.csv). São três áreas, Backend, Segurança e Análise de Dados, cada uma com uma pesquisa por palavras-chave e outra em linguagem natural. A comparação usa o JSON local, sem filtros adicionais, planeamento semântico ou pedidos à API do ITJobs.

Depois de obter cada ranking, o script consulta os [rótulos de relevância](avaliacao/rotulos_preliminares.csv) para calcular a Precision@5 e a nDCG@5. Os critérios de atribuição dos graus 0, 1 e 2 estão no [protocolo de avaliação](avaliacao/README.md).

Na primeira utilização, se o modelo de embeddings ainda não estiver disponível no computador, descarregá-lo com ligação à Internet a partir da raiz do projeto:

```powershell
.\.venv\Scripts\python.exe -c "from src.ranking_embeddings import carregar_modelo; carregar_modelo()"
```

Com o modelo já disponível localmente, executar a comparação em modo offline:

```powershell
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
.\.venv\Scripts\python.exe -m avaliacao.comparar
```

O comando substitui o [CSV de resultados](avaliacao/resultados.csv) com uma linha por perfil e método. O tempo médio inclui três execuções por perfil após aquecimento. O carregamento inicial do modelo é medido à parte e os tempos variam consoante o computador.

### Verificação do comportamento do agente

O comando abaixo executa cenários de planeamento e recuperação. A ampliação, o timeout e a chave inválida usam respostas simuladas do ITJobs. Os resultados são guardados em [comportamento.csv](avaliacao/comportamento.csv).

```powershell
.\.venv\Scripts\python.exe -m avaliacao.comportamento
```

## Organização do código

| Ficheiros | Responsabilidade |
|---|---|
| `app.py` | Formulário Streamlit, resultados e explicações |
| `src/agente.py` | Plano, estado de execução, ferramentas e decisões |
| `src/itjobs_api.py`, `src/normalizacao.py`, `src/preparacao.py` | Recolha e preparação das ofertas |
| `src/filtros.py`, `src/ranking_tfidf.py`, `src/ranking_embeddings.py` | Filtros e ordenação |
| `src/planeamento_semantico.py`, `src/memoria.py` | Identificação de áreas e preferências locais |
| `src/main.py` | Demonstração anterior de TF-IDF no terminal com perfil fixo |
| `tests/`, `avaliacao/` | Testes automatizados e experiências independentes |
