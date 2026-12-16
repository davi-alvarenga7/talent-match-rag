"""TalentMatch AI — Interface Streamlit (modos RH e Comercial).

Execução local:
    streamlit run app.py

Produção (Streamlit Community Cloud):
    Conecte ao repositório GitHub e aponte para este arquivo (app.py).
    Cadastre as variáveis de ambiente na aba Secrets do app.
"""

from __future__ import annotations

import os
import sys
from typing import Optional

import streamlit as st

# Garante que o pacote src seja importável (executado direto ou via streamlit run)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)
SRC_DIR = os.path.join(CURRENT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from graph import executar  # noqa: E402
from schemas import EvaluationBatch  # noqa: E402


# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="TalentMatch AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Sidebar — Configurações
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Configurações")

    perfil = st.radio(
        "Perfil de resposta",
        options=["rh", "comercial"],
        format_func=lambda x: "👥 RH — Triagem & Entrevista" if x == "rh" else "💼 Comercial — Mini-bios Executivas",
        index=0,
        help="RH: focado em triagem e perguntas de entrevista.\nComercial: focado em mini-bios executivas para clientes.",
    )

    st.divider()

    st.subheader("Chave da OpenRouter (opcional)")
    api_key_input = st.text_input(
        "Sua chave da OpenRouter",
        type="password",
        help="Deixe em branco para usar a chave configurada nos Secrets/.env.",
    )
    modelo_input = st.text_input(
        "Modelo (opcional)",
        value="",
        placeholder="ex.: openrouter/auto",
        help="Deixe em branco para usar o modelo padrão.",
    )
    temperatura = st.slider(
        "Temperatura",
        min_value=0.0,
        max_value=1.0,
        value=0.1,
        step=0.1,
        help="Quanto menor, mais determinístico.",
    )

    st.divider()

    if st.button("🔄 Reindexar currículos (rebuild FAISS)", use_container_width=True):
        # Força a reconstrução do índice removendo o vectorstore existente
        import shutil

        raiz = os.path.dirname(os.path.abspath(__file__))
        vectorstore_dir = os.path.join(raiz, "vectorstore")
        if os.path.exists(vectorstore_dir):
            shutil.rmtree(vectorstore_dir)
            st.success("Índice removido. Será recriado na próxima busca.")
        else:
            st.info("Nenhum índice encontrado para remover.")

    st.divider()
    st.caption("TalentMatch AI • LangChain + LangGraph + OpenRouter + Streamlit")


# ---------------------------------------------------------------------------
# Área principal
# ---------------------------------------------------------------------------
st.title("🎯 TalentMatch AI")
st.caption("Assistente inteligente de triagem de currículos e alocação de talentos")

st.markdown(
    "Faça uma pergunta em linguagem natural para buscar candidatos no banco de currículos. "
    "Exemplo: *Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado.*"
)

pergunta = st.text_area(
    "Sua busca",
    height=120,
    placeholder="Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado",
)

col_buscar, col_limpar = st.columns([1, 1])
with col_buscar:
    btn_buscar = st.button("🔍 Buscar candidatos", type="primary", use_container_width=True)
with col_limpar:
    if st.button("🗑️ Limpar", use_container_width=True):
        st.session_state.pop("resultado", None)
        st.rerun()

# ---------------------------------------------------------------------------
# Execução da busca
# ---------------------------------------------------------------------------
if btn_buscar and pergunta.strip():
    with st.spinner("Processando busca... (isso pode levar alguns instantes na primeira execução)"):
        try:
            # Sobrescreve config via variáveis de ambiente se o usuário informou na sidebar
            if api_key_input:
                os.environ["OPENROUTER_API_KEY"] = api_key_input
            if modelo_input:
                os.environ["OPENROUTER_MODEL"] = modelo_input
            os.environ["LLM_TEMPERATURE"] = str(temperatura)

            # Limpa cache de config para pegar os novos valores
            try:
                from config import get_settings
                get_settings.cache_clear()
            except Exception:
                pass

            estado = executar(pergunta.strip(), perfil)
            st.session_state["resultado"] = estado
            st.session_state["erro"] = estado.get("erro")
        except Exception as exc:
            st.session_state["erro"] = str(exc)
            st.session_state["resultado"] = None

# ---------------------------------------------------------------------------
# Exibição de erro
# ---------------------------------------------------------------------------
if st.session_state.get("erro"):
    st.error(f"Erro durante a execução: {st.session_state['erro']}")
    with st.expander("💡 Dicas"):
        st.markdown(
            "- Certifique-se de que a variável `OPENROUTER_API_KEY` esteja configurada (`.env` local ou Secrets no Streamlit Cloud).\n"
            "- Na primeira execução, o índice FAISS é criado a partir dos PDFs em `data/curriculos/`.\n"
            "- Execute `python scripts/generate_resumes.py` para gerar os 12 currículos fictícios de teste.\n"
            "- Se exceder a cota do modelo gratuito, informe sua própria chave/modelo na barra lateral."
        )

# ---------------------------------------------------------------------------
# Exibição do resultado
# ---------------------------------------------------------------------------
resultado = st.session_state.get("resultado")
if resultado and resultado.get("resultado"):
    batch: EvaluationBatch = resultado["resultado"]

    st.divider()
    st.subheader("📊 Resultado da Busca")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Candidatos encontrados", batch.total_encontrados)
    with col2:
        st.metric("Compatíveis", len(batch.compatíveis))
    with col3:
        st.metric("Alternativas", len(batch.alternativas))

    st.markdown(f"**Busca:** {batch.busca}")
    st.markdown(f"**Perfil:** {'👥 RH' if batch.perfil == 'rh' else '💼 Comercial'}")

    st.divider()

    # Resumo geral
    st.markdown("### 📝 Resumo")
    st.write(batch.resumo_geral)

    # Candidatos compatíveis
    if batch.compatíveis:
        st.markdown("### ✅ Candidatos Compatíveis")
        for av in batch.compatíveis:
            with st.expander(
                f"{av.nome} — Score: {av.score_aderencia:.2f} ({av.compatibilidade})"
            ):
                st.markdown(f"**Arquivo:** {av.arquivo}")
                if av.pontos_fortes:
                    st.markdown("**Pontos fortes:**")
                    for pf in av.pontos_fortes:
                        st.markdown(f"- {pf}")
                if av.evidencias:
                    st.markdown("**Evidências:**")
                    for ev in av.evidencias:
                        st.markdown(f"- {ev}")
                if av.lacunas:
                    st.markdown("**Lacunas:**")
                    for lac in av.lacunas:
                        st.markdown(f"- {lac}")
                if batch.perfil == "rh" and av.perguntas_entrevista:
                    st.markdown("**Perguntas sugeridas para entrevista:**")
                    for pq in av.perguntas_entrevista:
                        st.markdown(f"- {pq}")
                if batch.perfil == "comercial" and av.resumo_execucional:
                    st.markdown("**Mini-bio executiva:**")
                    st.info(av.resumo_execucional)

    # Alternativas
    if batch.alternativas:
        st.markdown("### ⚠️ Alternativas Mais Próximas")
        st.caption("Abaixo do limite de aderência. Confira o que falta em cada perfil.")
        for alt in batch.alternativas:
            with st.expander(
                f"{alt.nome} — Score: {alt.score_aderencia:.2f} ({alt.compatibilidade})"
            ):
                st.markdown(f"**Arquivo:** {alt.arquivo}")
                if alt.pontos_fortes:
                    st.markdown("**Pontos fortes:**")
                    for pf in alt.pontos_fortes:
                        st.markdown(f"- {pf}")
                if alt.lacunas:
                    st.markdown("**O que falta:**")
                    for lac in alt.lacunas:
                        st.markdown(f"- {lac}")
                if alt.resumo_execucional:
                    st.markdown("**Mini-bio executiva:**")
                    st.info(alt.resumo_execucional)

    if not batch.compatíveis and not batch.alternativas:
        st.warning("Nenhum candidato foi encontrado. Tente ajustar os critérios da busca.")

    # Log do grafo (passo a passo)
    with st.expander("🔧 Log do grafo (passo a passo)"):
        st.json({
            "pergunta": resultado.get("pergunta"),
            "perfil": resultado.get("perfil"),
            "passo_atual": resultado.get("passo_atual"),
            "candidatos_encontrados": resultado.get("candidatos_encontrados"),
            "erro": resultado.get("erro"),
        })

elif btn_buscar and not pergunta.strip():
    st.warning("Digite uma busca antes de continuar.")

# ---------------------------------------------------------------------------
# Rodapé
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "TalentMatch AI — Desenvolvido com LangChain, LangGraph, OpenRouter, FAISS e Streamlit. "
    "Embeddings locais gratuitos (sentence-transformers/all-MiniLM-L6-v2)."
)
