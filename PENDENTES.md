# 📋 Pendências — TalentMatch AI

Este documento lista os processos que **não puderam ser concluídos** nesta máquina (falta de permissão para instalar o Python/git) e devem ser continuados em outra máquina.

---

## 1. ✅ O que já está pronto

| Item | Status |
|------|--------|
| Estrutura de diretórios conforme `base_proj.md` | Concluído |
| `requirements.txt` (versões corrigidas para Python 3.13) | Concluído |
| `.env.example` | Concluído |
| `.gitignore` | Concluído |
| `src/__init__.py` | Concluído |
| `src/config.py` | Concluído |
| `src/schemas.py` | Concluído |
| `src/ingest.py` | Concluído |
| `src/state.py` | Concluído |
| `src/nodes.py` | Concluído |
| `src/graph.py` | Concluído |
| `app.py` (interface Streamlit) | Concluído |
| `scripts/generate_resumes.py` (inclui sanitização Unicode) | Concluído |
| `README.md` | Concluído |
| `DOCUMENTACAO.md` | Concluído |
| `setup.ps1` (script de setup automatizado) | Concluído |
| `pytest.ini` | Concluído |
| `tests/` (38 testes, todos passando) | Concluído |
| `data/curriculos/` (12 PDFs fictícios gerados) | Concluído |

---

## 2. ⏳ O que falta fazer (na outra máquina)

### 2.1. Instalar o Python 3.11+

O Python não pôde ser instalado nesta máquina por falta de permissão de administrador.

**Passos:**
1. Baixe o instalador em: https://www.python.org/downloads/windows/
2. Instale o Python 3.11+ (marque "Add Python to PATH")
3. Verifique: `python --version`

### 2.2. Criar o ambiente virtual e instalar dependências

```bash
# Na raiz do projeto (talent-match-rag/)
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/macOS

pip install --upgrade pip
pip install -r requirements.txt
```

> **Nota:** As versões do `requirements.txt` já estão corrigidas para evitar conflitos de dependência (usando `>=` em vez de `==` fixo).

### 2.3. Configurar as credenciais da OpenRouter

1. Obtenha uma chave gratuita em: https://openrouter.ai
2. Copie o template:
   ```bash
   copy .env.example .env     # Windows
   cp .env.example .env       # Linux/macOS
   ```
3. Edite o arquivo `.env` e preencha:
   ```ini
   OPENROUTER_API_KEY=sua_chave_aqui
   OPENROUTER_MODEL=openrouter/auto
   LLM_TEMPERATURE=0.1
   TOP_K=10
   ADHERENCE_THRESHOLD=0.6
   ```

### 2.4. Gerar os currículos fictícios de teste (se necessário)

```bash
python scripts/generate_resumes.py
```

Isso criará 12 PDFs em `data/curriculos/`.

### 2.5. Executar os testes

```bash
python -m pytest tests/ -v
```

Deve retornar **38 passed**.

### 2.6. Rodar a aplicação

```bash
streamlit run app.py
```

Acesse: `http://localhost:8501`

### 2.7. Deploy no Streamlit Community Cloud (produção)

1. Faça push do código para um repositório GitHub
2. Conecte o repositório ao [Streamlit Community Cloud](https://streamlit.io/cloud)
3. Aponte para `app.py`
4. Na aba **Secrets**, adicione:
   ```toml
   OPENROUTER_API_KEY = "sua_chave_aqui"
   ```

---

## 3. 🐙 Repositório Git

Um repositório git local foi inicializado com `git init`.

**Próximos passos (na outra máquina ou com permissão de git):**

```bash
# Na raiz do projeto
git init                          # já feito
git add .
git commit -m "feat: implementação inicial do TalentMatch AI"

# Adicionar o remote (substitua pela URL do seu repositório)
git remote add origin https://github.com/seu-usuario/talent-match-rag.git

# Push
git branch -M main
git push -u origin main
```

> **Nota:** Não foi possível fazer o push nesta máquina porque não há permissão para instalar/configurar o git e não há credenciais do GitHub disponíveis.

---

## 4. 🔧 Problemas conhecidos e soluções

| Problema | Solução |
|----------|---------|
| `faiss-cpu==1.8.0.post0` não encontrado | Corrigido para `faiss-cpu>=1.16.1` no `requirements.txt` |
| `langchain-huggingface==0.1.4` não encontrado | Corrigido para `langchain-huggingface>=1.2.3` no `requirements.txt` |
| Conflito de versões `langchain` vs `langchain-community` | Corrigido usando `>=` em vez de `==` fixo |
| Caracteres Unicode no fpdf2 (Helvetica) | Corrigido com função `_sanitize_texto()` em `generate_resumes.py` |
| `chatopenai.api_key` não exposto na versão nova | Testes ajustados para não acessar `api_key` diretamente |

---

## 5. 📄 Arquivos criados nesta máquina

```
talent-match-rag/
├── .env.example
├── .env                         (cópia do .env.example, sem chave real)
├── .gitignore
├── PENDENTES.md                 (este arquivo)
├── README.md
├── DOCUMENTACAO.md
├── requirements.txt
├── setup.ps1
├── pytest.ini
├── app.py
├── data/curriculos/*.pdf        (12 arquivos)
├── scripts/generate_resumes.py
├── src/__init__.py
├── src/config.py
├── src/schemas.py
├── src/ingest.py
├── src/state.py
├── src/nodes.py
├── src/graph.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_config.py
    ├── test_schemas.py
    ├── test_ingest.py
    ├── test_nodes.py
    ├── test_graph.py
    └── test_e2e.py
```

---

**Boa continuação na outra máquina!** Quando tiver o Python e o git configurados, basta seguir os passos da seção 2 e 3 acima.