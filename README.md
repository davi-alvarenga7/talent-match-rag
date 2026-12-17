# 🎯 TalentMatch AI — Assistente Inteligente de Banco de Currículos

— Assistente de triagem de currículos (RH) e alocação de talentos (Comercial) construído com **LangChain**, **LangGraph**, **OpenRouter** e **Streamlit**.

O TalentMatch AI resolve o gargalo de buscar perfis específicos em dezenas de currículos em PDF usando buscas manuais ou palavras-chave rígidas. O usuário faz perguntas em linguagem natural (ex.: *"Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado"*) e o agente:

> **Acesso online:** O projeto pode ser acessado através do link: https://talentmatchai-br.streamlit.app/
>
> **⚠️ Dados fictícios:** As informações utilizadas nos currículos são totalmente fictícias, criadas exclusivamente para uso em testes e demonstração.

1. Extrai critérios estruturados da pergunta.
2. Recupera trechos relevantes de currículos indexados via **RAG** (FAISS).
3. Avalia a aderência de cada candidato com base estrita nas evidências do documento.
4. Adapta a resposta ao perfil selecionado (**RH** → triagem e perguntas de entrevista; **Comercial** → mini-bios executivas para clientes).
5. Aplica um **desvio condicional no LangGraph**: se houver candidatos compatíveis, apresenta o ranqueamento; se não houver aderência suficiente, indica as alternativas mais próximas e o que falta em cada perfil.

---

## 🏗️ Arquitetura e Fluxo

O projeto segue o padrão RAG com orquestração de agentes em grafo (LangGraph). O fluxo é linear e determinado:

![Grafo do Orquestrador (Graphviz)](./docs/grafo_orquestrador_dot.png)

*Fluxo: extrair_criterios → recuperar_documentos → avaliar_candidatos → formatar_saida → END*

### Camadas do sistema

| Camada | Tecnologia | Responsabilidade |
|--------|-----------|------------------|
| Interface | Streamlit | UI interativa com modos RH e Comercial |
| Orquestração | LangGraph | Grafo de estados que coordena os nós do pipeline |
| Agentes/LLM | LangChain + OpenRouter | Extração, avaliação e formatação de respostas |
| Validação | Pydantic v2 | Contratos tipados para critérios e avaliações |
| Busca vetorial | FAISS + sentence-transformers | Indexação e similaridade semântica de currículos |
| Ingestão | PyPDF | Leitura e extração de texto de PDFs |

### Estado compartilhado (`GraphState`)

Um único objeto `TypedDict` trafega entre todos os nós, contendo: pergunta, perfil, critérios extraídos, documentos recuperados, candidatos encontrados, avaliações, resultado, erro e passo atual do grafo.

---

## 🛠️ Stack Tecnológica

| Camada | Ferramenta / Pacote | Finalidade |
| :--- | :--- | :--- |
| Linguagem & Ambiente | Python 3.11+, `venv`, `python-dotenv` | Isolamento de pacotes e gestão de variáveis de ambiente |
| Orquestração & Agentes | LangChain, LangGraph, LangChain-OpenRouter, LangChain-Community, LangChain-HuggingFace | Integração com OpenRouter, RAG, structured output e fluxo em grafo |
| Validação de Dados | Pydantic v2 | Contratos tipados para critérios de busca e avaliação de candidatos |
| Ingestão & Busca Vetorial | PyPDF, FAISS-CPU, sentence-transformers | Leitura de PDFs, chunking, embeddings locais e busca por similaridade |
| Geração de Dados Fictícios | fpdf2 | Geração de 12 currículos fictícios em PDF para testes |
| Interface Web | Streamlit | UI interativa com modos RH e Comercial |

### Modelos utilizados

- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2` (local, gratuito, sem custo de API).
- **LLM:** Qualquer modelo via [OpenRouter](https://openrouter.ai) (configurável via `OPENROUTER_MODEL`). Suporta modelos gratuitos e de baixo custo.

---

## 📦 Instalação e Execução Local

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/talent-match-rag.git
cd talent-match-rag
```

### 2. Crie o ambiente virtual e instale as dependências

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure as variáveis de ambiente

Copie o template e preencha com sua chave da OpenRouter:

```bash
cp .env.example .env
```

Edite o arquivo `.env`:

```ini
OPENROUTER_API_KEY=sua_chave_openrouter_aqui
OPENROUTER_MODEL=openrouter/auto
LLM_TEMPERATURE=0.1
TOP_K=10
ADHERENCE_THRESHOLD=0.6
```

> Você pode obter uma chave gratuita em [https://openrouter.ai](https://openrouter.ai).

### 4. Gere os currículos fictícios (dados de teste)

O projeto inclui 12 currículos fictícios variados. Para gerá-los:

```bash
python scripts/generate_resumes.py
```

Os PDFs serão salvos em `data/curriculos/`.

### 5. Execute a aplicação

```bash
streamlit run app.py
```

Acesse `http://localhost:8501` no navegador.

---

## 🧪 Como Testar

1. Informe sua chave da OpenRouter na barra lateral (ou use a configurada nos Secrets/.env).
2. Selecione o perfil: **RH** ou **Comercial**.
3. Digite uma busca em linguagem natural, por exemplo:
   - *"Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado"*
   - *"Cientista de dados com PySpark e machine learning"*
   - *"QA automação com Cypress e testes de API"*
4. Clique em **Buscar candidatos**.
5. Veja o ranqueamento, pontos fortes, lacunas e (no modo RH) perguntas sugeridas para entrevista.

---

## 📁 Estrutura do Projeto

```text
talent-match-rag/
├── .venv/                       # Ambiente virtual Python (ignorado no Git)
├── .env                         # Credenciais locais (ignorado no Git)
├── .env.example                 # Template de variáveis de ambiente
├── .gitignore
├── requirements.txt
├── README.md                    # Este arquivo (apresentação pública e técnica)
├── app.py                       # Interface Streamlit (UI + modos RH/Comercial)
├── data/
│   └── curriculos/              # 12 PDFs fictícios variados
├── vectorstore/                 # Índice FAISS pré-gerado para boot rápido
├── scripts/
│   └── generate_resumes.py      # Script para gerar os 12 currículos fictícios em PDF
├── tests/
│   ├── conftest.py
│   ├── test_config.py
│   ├── test_schemas.py
│   ├── test_ingest.py
│   ├── test_nodes.py
│   ├── test_graph.py
│   └── test_e2e.py
└── src/
    ├── __init__.py
    ├── config.py                # Carregamento de env/secrets e factory do ChatOpenAI (OpenRouter)
    ├── schemas.py               # Schemas Pydantic (SearchCriteria, CandidateEvaluation, EvaluationBatch)
    ├── ingest.py                # Leitura de PDFs, chunking e construção/carregamento do FAISS
    ├── state.py                 # GraphState (TypedDict) do LangGraph
    ├── nodes.py                 # Nós e função de roteamento condicional
    └── graph.py                 # Compilação do StateGraph e exportação de diagrama
```

---

## 📋 Regras de Negócio

### Fluxo do Agente (LangGraph)

1. **extrair_criterios** — Estrutura a pergunta em linguagem natural em um objeto `SearchCriteria` (Pydantic).
2. **recuperar_documentos** — Executa busca vetorial semântica no índice FAISS a partir dos critérios extraídos.
3. **avaliar_candidatos** — Para cada currículo recuperado, a LLM avalia a aderência com base estrita nas evidências do documento, gerando um `CandidateEvaluation`.
4. **formatar_saida** — Monta o `EvaluationBatch` final, separando candidatos em **compatíveis** (score >= threshold) e **alternativas** (abaixo do threshold), e formata o resumo conforme o perfil (RH ou Comercial).

### Limite de Aderência

O limite padrão é `ADHERENCE_THRESHOLD=0.6` (configurável via `.env`). Candidatos com score >= 0.6 são considerados compatíveis; abaixo disso, são tratadas como alternativas.

### Perfis de Resposta

| Perfil | Foco | Conteúdo destacado |
| :--- | :--- | :--- |
| **RH** | Triagem e entrevista | Ranqueamento, pontos fortes, perguntas sugeridas para entrevista, lacunas. |
| **Comercial** | Apresentação a clientes | Mini-bios executivas, valor agregado, principais tecnologias/experiência. |

### Desvio Condicional

- Se houver candidatos compatíveis → apresenta ranqueamento + resposta formatada.
- Se não houver aderência suficiente → indica alternativas mais próximas + o que falta em cada perfil.
- Se não houver nenhum candidato → informa que nenhum perfil foi encontrado e sugere ajustes na busca.

---

## ⚠️ Tratamento de Falhas

| Cenário | Comportamento |
| :--- | :--- |
| Chave da OpenRouter não configurada | Erro exibido na UI com dicas de como configurar (`.env` ou Secrets). |
| Nenhum PDF em `data/curriculos/` e índice não existente | Erro informativo indicando para rodar `scripts/generate_resumes.py`. |
| Falha ao parsear JSON da LLM | Avaliação de fallback com score 0.0 e mensagem "Não foi possível avaliar automaticamente." |
| Limite de cota do modelo gratuito | Usuário pode informar sua própria chave/modelo na barra lateral. |
| Primeira execução (índice não existe) | O índice FAISS é construído automaticamente a partir dos PDFs e salvo em `vectorstore/`. |

---

## ☁️ Estratégia de Deploy (Streamlit Community Cloud)

O projeto está preparado para deploy 100% gratuito no [Streamlit Community Cloud](https://streamlit.io/cloud):

1. Faça fork deste repositório.
2. Conecte o repositório ao Streamlit Community Cloud.
3. Aponte para `app.py`.
4. Na aba **Secrets**, adicione `OPENROUTER_API_KEY`.
5. Deploy. A aplicação ficará disponível em uma URL pública `*.streamlit.app`.

### Características do deploy

- **Sem infraestrutura complexa:** dispensa Docker, servidor dedicado ou proxy/CORS.
- **Banco vetorial local:** FAISS embutido, sem dependência de servidores vetoriais externos.
- **Embeddings gratuitos:** `all-MiniLM-L6-v2` executa localmente, sem custo de API.
- **Gerenciamento seguro de credenciais:** `.env` localmente; `st.secrets` na produção.

---

## 🔐 Segurança

- Nunca commite o arquivo `.env` (já ignorado pelo `.gitignore`).
- Em produção no Streamlit Community Cloud, use a aba **Secrets** para injetar `OPENROUTER_API_KEY` sem expor no código-fonte.
- A barra lateral permite que o recrutador informe sua própria chave/modelo caso atinja o limite de cota do modelo gratuito.

---

## 📄 Licença

Projeto de portfólio. Livre para uso e estudo.

---

Desenvolvido por **Davi Alvarenga** — Banco de Currículos · TalentMatch AI
