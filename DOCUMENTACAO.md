# DOCUMENTACAO.md — TalentMatch AI

> Especificação técnica completa, estratégia de deploy, regras de negócio, tratamento de falhas e guia passo a passo de implementação.
> **Spec-Driven Development (`SPEC-001`)**

---

## 1. Visão Geral e Contexto do Projeto

O **TalentMatch AI** é uma aplicação de portfólio voltada para avaliação técnica por recrutadores, tech leads e gestores. O projeto resolve um gargalo operacional comum em empresas de tecnologia, consultorias e áreas de RH: buscar perfis específicos em dezenas de currículos em PDF usando buscas manuais ou palavras-chave rígidas.

Com o sistema, o usuário faz perguntas em linguagem natural (ex.: *"Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado"*), e o agente:

1. Extrai critérios estruturados da pergunta.
2. Recupera trechos relevantes de currículos indexados via **RAG** (*Retrieval-Augmented Generation*).
3. Avalia a aderência de cada candidato com base estrita nas evidências do documento.
4. Adapta a resposta ao perfil selecionado (**RH** para triagem e perguntas de entrevista; **Comercial** para mini-bios executivas e apresentação a clientes).
5. Aciona um **desvio condicional no LangGraph**: se houver candidatos compatíveis, apresenta o ranqueamento e a resposta formatada; se não houver aderência suficiente, indica as alternativas mais próximas e o que falta em cada perfil.

---

## 2. Estratégia de Deploy (Simplicidade e Baixo Atrito)

### 2.1. Streamlit Community Cloud (100% Gratuito)
* **Sem infraestrutura complexa:** Dispensa Docker, gerenciamento de servidor dedicado, configuração manual de proxy/CORS ou separação de backend/frontend.
* **Fluxo de publicação:** Conecta diretamente ao repositório no GitHub, aponta para `app.py` e disponibiliza uma URL pública (`https://seu-projeto.streamlit.app`).
* **Gerenciamento seguro de credenciais (`.env` -> Secrets):** Localmente o projeto usa `.env`; em produção no Streamlit Community Cloud, as variáveis são cadastradas na aba **Secrets** do app e injetadas no ambiente sem exposição de chaves no código-fonte.

### 2.2. Banco Vetorial Local / Embarcado (FAISS)
* Evita dependência de servidores externos de banco vetorial que podem expirar, exigir cartão ou gerar latência de rede adicional.
* Utiliza **FAISS** (`faiss-cpu`) com índice pré-gerado em `vectorstore/` para inicialização rápida e fallback automático na aplicação caso `vectorstore/` ainda não exista.

### 2.3. Custo Zero ou Baixo Custo de Operação
* **Embeddings locais gratuitos:** Utiliza `sentence-transformers/all-MiniLM-L6-v2` via `langchain-huggingface`, evitando custos extras de API para vetorização.
* **Roteamento via OpenRouter:** Usa `ChatOpenAI` apontando para `https://openrouter.ai/api/v1`, permitindo configurar modelos gratuitos ou de baixo custo via variável de ambiente, além de oferecer um campo opcional na barra lateral para que o recrutador informe sua própria chave ou modelo caso ocorra limite de cota durante o teste.

---

## 3. Stack Tecnológica e Ambiente

* **Linguagem:** Python 3.11+
* **Isolamento de Ambiente:** `venv` + `requirements.txt`
* **Variáveis de Ambiente:** `python-dotenv` (`.env` em desenvolvimento local e `st.secrets` / variáveis de ambiente em produção)
* **Orquestração e Agentes:**
  * `langchain`
  * `langchain-core`
  * `langchain-community`
  * `langchain-openai` (adaptador compatível com a API do OpenRouter)
  * `langgraph`
* **Validação e Tipagem:** `pydantic` (v2) e `typing` (`TypedDict`, `Literal`, `Optional`)
* **Ingestão e Busca Vetorial:**
  * `pypdf` (extração de texto de PDFs)
  * `faiss-cpu` (índice vetorial leve em disco/memória)
  * `langchain-huggingface` + `sentence-transformers` (embeddings locais `all-MiniLM-L6-v2`)
* **Geração de Dados Fictícios:** `fpdf2` (criação de 12 currículos fictícios em PDF)
* **Interface Web:** `streamlit` (hospedado no Streamlit Community Cloud)

### Tabela Resumo da Stack

| Camada | Ferramenta / Pacote | Finalidade |
| :--- | :--- | :--- |
| Linguagem & Ambiente | Python 3.11+, `venv`, `python-dotenv` | Isolamento de pacotes e gestão de variáveis de ambiente |
| Orquestração & Agentes | `langchain`, `langchain-core`, `langchain-community`, `langchain-openai`, `langgraph` | Integração com OpenRouter, RAG, *structured output* e fluxo em grafo |
| Validação de Dados | `pydantic` | Contratos tipados para critérios de busca e avaliação de candidatos |
| Ingestão & Busca Vetorial | `pypdf`, `faiss-cpu`, `langchain-huggingface`, `sentence-transformers` | Leitura de PDFs, *chunking*, embeddings locais e busca por similaridade |
| Geração de Dados Fictícios | `fpdf2` | Geração reproduzível de 12 currículos fictícios em PDF para testes |
| Interface Web | `streamlit` | UI interativa com modos **RH** e **Comercial**, consultas rápidas e log do grafo |

---

## 4. Estrutura de Diretórios

```text
talent-match-rag/
├── .venv/                       # Ambiente virtual Python (ignorado no Git)
├── .env                         # Credenciais locais (ignorado no Git)
├── .env.example                 # Template de variáveis de ambiente
├── .gitignore
├── requirements.txt
├── DOCUMENTACAO.md              # Este documento completo de especificação e implementação
├── README.md                    # Apresentação pública + diagrama do grafo + instruções de uso
├── app.py                       # Interface Streamlit (UI + modos RH/Comercial)
├── data/
│   └── curriculos/              # 12 PDFs fictícios variados (ex.: 01_ana_silva_backend.pdf)
├── vectorstore/                 # Índice FAISS pré-gerado para boot rápido em produção
├── scripts/
│   └── generate_resumes.py      # Script para gerar os 12 currículos fictícios em PDF
└── src/
    ├── __init__.py
    ├── config.py                # Carregamento de env/secrets e factory do ChatOpenAI (OpenRouter)
    ├── schemas.py               # Schemas Pydantic (SearchCriteria, CandidateEvaluation, EvaluationBatch)
    ├── ingest.py                # Leitura de PDFs, chunking e construção/carregamento do FAISS
    ├── state.py                 # Definição do GraphState (TypedDict) do LangGraph
    ├── nodes.py                 # Implementação dos nós e da função de roteamento condicional
    └── graph.py                 # Compilação do StateGraph e exportação de diagrama
```

---

## 5. Regras de Negócio

### 5.1. Fluxo do Agente (LangGraph)

O grafo de orquestração segue a ordem:

1. **extrair_criterios** — Estrutura a pergunta em linguagem natural em um objeto `SearchCriteria` (Pydantic).
2. **recuperar_documentos** — Executa busca vetorial semântica no índice FAISS a partir dos critérios extraídos.
3. **avaliar_candidatos** — Para cada currículo recuperado, a LLM avalia a aderência com base estrita nas evidências do documento, gerando um `CandidateEvaluation`.
4. **formatar_saida** — Monta o `EvaluationBatch` final, separando candidatos em **compatíveis** (score >= threshold) e **alternativas** (abaixo do threshold), e formata o resumo conforme o perfil (RH ou Comercial).

### 5.2. Limite de Aderência

O limite padrão é `ADHERENCE_THRESHOLD=0.6` (configurável via `.env`). Candidatos com score >= 0.6 são considerados compatíveis; abaixo disso, são tratadas como alternativas.

### 5.3. Perfis de Resposta

| Perfil | Foco | Conteúdo destacado |
| :--- | :--- | :--- |
| **RH** | Triagem e entrevista | Ranqueamento, pontos fortes, perguntas sugeridas para entrevista, lacunas. |
| **Comercial** | Apresentação a clientes | Mini-bios executivas, valor agregado, principais tecnologias/experiência. |

### 5.4. Desvio Condicional

* Se houver candidatos compatíveis → apresenta ranqueamento + resposta formatada.
* Se não houver aderência suficiente → indica alternativas mais próximas + o que falta em cada perfil.
* Se não houver nenhum candidato → informa que nenhum perfil foi encontrado e sugere ajustes na busca.

---

## 6. Guia Passo a Passo de Implementação

### 6.1. Preparação do Ambiente

```bash
# 1. Criar pasta do projeto
mkdir talent-match-rag && cd talent-match-rag

# 2. Criar ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux / macOS

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com OPENROUTER_API_KEY
```

### 6.2. Geração dos Dados de Teste

```bash
python scripts/generate_resumes.py
```

Isso cria 12 currículos fictícios em `data/curriculos/`, variados por cargo, senioridade e área (backend, frontend, data, devops, qa, mobile, ux, full stack).

### 6.3. Execução da Aplicação

```bash
streamlit run app.py
```

Acesse `http://localhost:8501`.

### 6.4. Deploy no Streamlit Community Cloud

1. Push do código para um repositório GitHub público.
2. Acesse [https://streamlit.io/cloud](https://streamlit.io/cloud) e conecte o repositório.
3. Defina o arquivo principal como `app.py`.
4. Na aba **Secrets**, adicione:
   ```toml
   OPENROUTER_API_KEY = "sua_chave_aqui"
   ```
5. Deploy. A aplicação ficará disponível em uma URL pública `*.streamlit.app`.

---

## 7. Tratamento de Falhas

| Cenário | Comportamento |
| :--- | :--- |
| Chave da OpenRouter não configurada | Erro exibido na UI com dicas de como configurar (`.env` ou Secrets). |
| Nenhum PDF em `data/curriculos/` e índice não existente | Erro informativo indicando para rodar `scripts/generate_resumes.py`. |
| Falha ao parsear JSON da LLM | Avaliação de fallback com score 0.0 e mensagem "Não foi possível avaliar automaticamente." |
| Limite de cota do modelo gratuito | Usuário pode informar sua própria chave/modelo na barra lateral. |
| Primeira execução (índice não existe) | O índice FAISS é construído automaticamente a partir dos PDFs e salvo em `vectorstore/`. |

---

## 8. Detalhes dos Módulos (`src/`)

### `config.py`
Carrega variáveis de ambiente (`.env` local ou `st.secrets` em produção) e expõe `build_llm()`, que constrói um `ChatOpenAI` apontando para a OpenRouter (`https://openrouter.ai/api/v1`). Permite sobrescrever modelo, temperatura e chave (útil para o campo opcional da barra lateral).

### `schemas.py`
Contratos Pydantic v2:
* `SearchCriteria` — critérios estruturados extraídos da pergunta (cargo, tecnologias, anos_experiencia, ingles, senioridade, areas, diferenciais, texto_original).
* `CandidateEvaluation` — avaliação de aderência de um candidato (score, compatibilidade, evidências, pontos fortes, lacunas, resumo executivo, perguntas de entrevista).
* `EvaluationBatch` — resultado de uma avaliação em lote (busca, critérios, total, compatíveis, alternativas, resumo geral, perfil).

### `ingest.py`
* `carregar_pdfs()` — lê todos os PDFs de um diretório com `PyPDFLoader`.
* `dividir_em_chunks()` — divide documentos em chunks (`RecursiveCharacterTextSplitter`, 500 chars, overlap 50).
* `construir_indice()` — constrói índice FAISS com embeddings `all-MiniLM-L6-v2` e opcionalmente persiste em disco.
* `carregar_ou_construir_indice()` — carrega o índice se existir; caso contrário, constrói a partir dos PDFs e salva.

### `state.py`
Define `GraphState` (`TypedDict`) — estado compartilhado entre todos os nós do LangGraph (pergunta, perfil, critérios, documentos recuperados, avaliações, resultado, erro, passo atual).

### `nodes.py`
Implementa os quatro nós do grafo:
* `extrair_criterios` — extrai `SearchCriteria` via LLM + `PydanticOutputParser`.
* `recuperar_documentos` — busca vetorial no FAISS.
* `avaliar_candidatos` — avalia aderência de cada currículo recuperado.
* `formatar_saida` — monta o `EvaluationBatch` conforme o perfil.

E a função de roteamento condicional `rotear_por_aderencia`.

### `graph.py`
Compila o `StateGraph` com o fluxo:
```
extrair_criterios -> recuperar_documentos -> avaliar_candidatos -> formatar_saida -> END
```
Expõe `executar(pergunta, perfil)` para invocação direta e `gerar_diagrama()` para exportar o diagrama do grafo.

---

## 9. Melhorias Futuras Sugeridas

* Adicionar cache de avaliações para evitar reprocessamento de currículos já analisados.
* Permitir upload de currículos pelo usuário via interface.
* Adicionar mais modelos de embedding e LLM selecionáveis.
* Exportar resultados em CSV/PDF.
* Testes unitários e de integração com `pytest`.

---

**TalentMatch AI** — Desenvolvido com LangChain, LangGraph, OpenRouter, FAISS e Streamlit.
Embeddings locais gratuitos: `sentence-transformers/all-MiniLM-L6-v2`.