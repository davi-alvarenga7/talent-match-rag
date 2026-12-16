"""Implementação dos nós e da função de roteamento condicional do LangGraph.

Nós:
    extrair_criterios   -> estrutura a pergunta em SearchCriteria (Pydantic)
    recuperar_documentos -> busca vetorial no FAISS (RAG)
    avaliar_candidatos  -> avalia aderência de cada candidato com evidências
    formatar_saida      -> monta o EvaluationBatch final de acordo com o perfil

Roteamento condicional:
    rotear_por_aderencia -> se houver compatíveis -> ranqueamento; senão -> alternativas + lacunas
"""

from __future__ import annotations

import json
import os
from typing import List

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from config import build_llm, get_settings
from ingest import carregar_ou_construir_indice
from schemas import (
    CandidateEvaluation,
    EvaluationBatch,
    SearchCriteria,
)

# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

PROMPT_EXTRAIR_CRITERIOS = """Você é um extrator de critérios de busca para currículos.
Dada a pergunta do usuário em português, extraia os critérios estruturados abaixo.
Retorne SOMENTE um objeto JSON válido, sem texto adicional.

Campos possíveis:
- cargo: string ou null
- tecnologias: lista de strings
- anos_experiencia: inteiro ou null
- ingles: "básico", "intermediário", "avançado", "fluente" ou null
- senioridade: "júnior", "pleno", "sênior", "líder", "arquiteto" ou null
- areas: lista de strings (ex.: backend, frontend, mobile, data, devops, qa, ux)
- diferenciais: lista de strings
- texto_original: a pergunta original

Pergunta do usuário: {pergunta}
"""

PROMPT_AVALIAR = """Você é um avaliador técnico de aderência de candidatos.
Avalie se o currículo abaixo atende aos critérios de busca, com base ESTRICTAMENTE nas evidências do documento.

Critérios de busca:
{criterios_json}

Currículo do candidato ({nome} - {arquivo}):
{texto_curriculo}

Retorne um JSON válido com os seguintes campos:
- score_aderencia: número de 0.0 a 1.0 (0 = não atende, 1 = atende plenamente)
- compatibilidade: "alta", "media" ou "baixa"
- evidencias: lista de trechos curtos do currículo que sustentam a avaliação
- pontos_fortes: lista de pontos fortes alinhados aos critérios
- lacunas: lista do que falta no candidato para atender plenamente
- resumo_execucional: mini-bio executiva de 2-3 frases para apresentação a clientes
- perguntas_entrevista: lista de 2-3 perguntas sugeridas para entrevista (modo RH)

Se o currículo não tiver informações suficientes para avaliar um critério, considere como não atendido e registre na lacuna.
Retorne SOMENTE o JSON, sem texto adicional.
"""

PROMPT_FORMATAR_RH = """Você é um recrutador técnico. A partir da busca e das avaliações abaixo, produza um resumo em português para o modo RH.

Busca: {pergunta}
Critérios: {criterios_json}
Candidatos compatíveis: {compatíveis_json}
Candidatos alternativos: {alternativas_json}

Instruções:
1. Apresente o ranqueamento dos candidatos compatíveis (maior score primeiro).
2. Para cada candidato, liste score, pontos fortes e perguntas sugeridas para entrevista.
3. Se houver alternativas, apresente as mais próximas e o que falta em cada perfil.
4. Se não houver compatíveis nem alternativas, informe que nenhum perfil foi encontrado e sugere ajustes na busca.
"""

PROMPT_FORMATAR_COMERCIAL = """Você é um consultor de talentos. A partir da busca e das avaliações abaixo, produza mini-bios executivas para apresentação a clientes (modo Comercial).

Busca: {pergunta}
Critérios: {criterios_json}
Candidatos compatíveis: {compatíveis_json}
Candidatos alternativos: {alternativas_json}

Instruções:
1. Apresente mini-bios executivas (2-3 frases cada) dos candidatos compatíveis, destacando o valor que trazem para o cliente.
2. Inclua nome, score de aderência e principais tecnologias/experiência.
3. Se houver alternativas, apresente brevemente com o que falta para atender plenamente.
4. Se não houver compatíveis nem alternativas, informe que nenhum perfil foi encontrado e sugere ajustes na busca.
"""


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------

def _llm() -> object:
    return build_llm()


def _extrair_texto_json(resposta: str) -> str:
    """Remove possíveis blocos de markdown e retorna apenas o JSON."""
    resposta = resposta.strip()
    if resposta.startswith("```"):
        resposta = resposta.split("```", 2)[1]
        if resposta.startswith("json"):
            resposta = resposta[4:]
    return resposta.strip()


# ---------------------------------------------------------------------------
# Nós
# ---------------------------------------------------------------------------

def extrair_criterios(state: dict) -> dict:
    """Extrai critérios estruturados da pergunta do usuário."""
    settings = get_settings()
    llm = build_llm()
    parser = PydanticOutputParser(pydantic_object=SearchCriteria)

    prompt = ChatPromptTemplate.from_template(PROMPT_EXTRAIR_CRITERIOS)
    chain = prompt | llm

    resposta = chain.invoke({"pergunta": state["pergunta"]})
    texto = _extrair_texto_json(resposta.content if hasattr(resposta, "content") else str(resposta))

    try:
        criterios = SearchCriteria.model_validate_json(texto)
    except Exception:
        # Fallback: tenta parsear como dict simples
        dados = json.loads(texto)
        criterios = SearchCriteria(**dados)

    criterios.texto_original = state["pergunta"]

    return {
        **state,
        "criterios": criterios,
        "passo_atual": "critérios extraídos",
    }


def recuperar_documentos(state: dict) -> dict:
    """Recupera trechos relevantes de currículos via busca vetorial (FAISS)."""
    settings = get_settings()
    criterios: SearchCriteria = state["criterios"]

    # Caminhos relativos à raiz do projeto (talent-match-rag/)
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    diretorio_pdfs = os.path.join(raiz, "data", "curriculos")
    diretorio_indice = os.path.join(raiz, "vectorstore")

    indice = carregar_ou_construir_indice(diretorio_pdfs, diretorio_indice)

    # Monta uma consulta semântica a partir dos critérios
    partes = []
    if criterios.cargo:
        partes.append(f"Cargo: {criterios.cargo}")
    if criterios.tecnologias:
        partes.append(f"Tecnologias: {', '.join(criterios.tecnologias)}")
    if criterios.areas:
        partes.append(f"Áreas: {', '.join(criterios.areas)}")
    if criterios.senioridade:
        partes.append(f"Senioridade: {criterios.senioridade}")
    if criterios.ingles:
        partes.append(f"Inglês: {criterios.ingles}")
    if criterios.diferenciais:
        partes.append(f"Diferenciais: {', '.join(criterios.diferenciais)}")
    consulta = "; ".join(partes) if partes else state["pergunta"]

    retriever = indice.as_retriever(search_kwargs={"k": settings.top_k})
    docs = retriever.invoke(consulta)

    # Extrai nomes únicos de arquivos
    arquivos = sorted({d.metadata.get("arquivo", "desconhecido.pdf") for d in docs})

    return {
        **state,
        "documentos_recuperados": docs,
        "candidatos_encontrados": arquivos,
        "passo_atual": "documentos recuperados",
    }


def avaliar_candidatos(state: dict) -> dict:
    """Avalia a aderência de cada candidato recuperado com base nas evidências."""
    settings = get_settings()
    llm = build_llm()
    criterios: SearchCriteria = state["criterios"]
    documentos: List[Document] = state["documentos_recuperados"]

    # Agrupa documentos por arquivo (currículo)
    conteudo_por_arquivo: dict[str, str] = {}
    for doc in documentos:
        arquivo = doc.metadata.get("arquivo", "desconhecido.pdf")
        conteudo_por_arquivo.setdefault(arquivo, "")
        conteudo_por_arquivo[arquivo] += "\n" + doc.page_content

    avaliacoes: List[CandidateEvaluation] = []

    for arquivo, texto in conteudo_por_arquivo.items():
        nome = arquivo.replace(".pdf", "").replace("_", " ").title()
        prompt = ChatPromptTemplate.from_template(PROMPT_AVALIAR)
        chain = prompt | llm

        resposta = chain.invoke({
            "criterios_json": criterios.model_dump_json(indent=2, ensure_ascii=False),
            "nome": nome,
            "arquivo": arquivo,
            "texto_curriculo": texto[:4000],  # limita tamanho para não estourar contexto
        })
        texto_json = _extrair_texto_json(
            resposta.content if hasattr(resposta, "content") else str(resposta)
        )

        try:
            dados = json.loads(texto_json)
            avaliacao = CandidateEvaluation(
                nome=nome,
                arquivo=arquivo,
                score_aderencia=float(dados.get("score_aderencia", 0.0)),
                compatibilidade=dados.get("compatibilidade", "baixa"),
                evidencias=dados.get("evidencias", []),
                pontos_fortes=dados.get("pontos_fortes", []),
                lacunas=dados.get("lacunas", []),
                resumo_execucional=dados.get("resumo_execucional", ""),
                perguntas_entrevista=dados.get("perguntas_entrevista", []),
            )
        except Exception:
            # Avaliação de fallback em caso de falha de parse
            avaliacao = CandidateEvaluation(
                nome=nome,
                arquivo=arquivo,
                score_aderencia=0.0,
                compatibilidade="baixa",
                evidencias=[],
                pontos_fortes=[],
                lacunas=["Não foi possível avaliar automaticamente."],
                resumo_execucional="",
                perguntas_entrevista=[],
            )

        avaliacoes.append(avaliacao)

    # Ordena por score decrescente
    avaliacoes.sort(key=lambda a: a.score_aderencia, reverse=True)

    return {
        **state,
        "avaliacoes": avaliacoes,
        "passo_atual": "candidatos avaliados",
    }


def formatar_saida(state: dict) -> dict:
    """Formata o resultado final conforme o perfil selecionado (RH ou Comercial)."""
    settings = get_settings()
    llm = build_llm()
    perfil: str = state["perfil"]
    criterios: SearchCriteria = state["criterios"]
    avaliacoes: List[CandidateEvaluation] = state["avaliacoes"]

    threshold = settings.adherence_threshold
    compatíveis = [a for a in avaliacoes if a.score_aderencia >= threshold]
    alternativas = [a for a in avaliacoes if a.score_aderencia < threshold]

    compatíveis_json = json.dumps(
        [a.model_dump() for a in compatíveis], ensure_ascii=False, indent=2
    )
    alternativas_json = json.dumps(
        [a.model_dump() for a in alternativas], ensure_ascii=False, indent=2
    )

    if perfil == "comercial":
        prompt = ChatPromptTemplate.from_template(PROMPT_FORMATAR_COMERCIAL)
    else:
        prompt = ChatPromptTemplate.from_template(PROMPT_FORMATAR_RH)

    chain = prompt | llm
    resposta = chain.invoke({
        "pergunta": state["pergunta"],
        "criterios_json": criterios.model_dump_json(indent=2, ensure_ascii=False),
        "compatíveis_json": compatíveis_json,
        "alternativas_json": alternativas_json,
    })
    resumo_geral = resposta.content if hasattr(resposta, "content") else str(resposta)

    resultado = EvaluationBatch(
        busca=state["pergunta"],
        critérios=criterios,
        total_encontrados=len(avaliacoes),
        compatíveis=compatíveis,
        alternativas=alternativas,
        resumo_geral=resumo_geral,
        perfil=perfil,  # type: ignore[arg-type]
    )

    return {
        **state,
        "resultado": resultado,
        "erro": None,
        "passo_atual": "concluído",
    }


# ---------------------------------------------------------------------------
# Roteamento condicional
# ---------------------------------------------------------------------------

def rotear_por_aderencia(state: dict) -> str:
    """Decide o próximo nó com base na presença de candidatos compatíveis.

    Retorna o nome do nó destino. Como todos os nós levam ao formatar_saida,
    este roteamento é usado principalmente para log e decisão de ramificação
    futura (ex.: ranqueamento vs. alternativas).
    """
    avaliacoes: List[CandidateEvaluation] = state.get("avaliacoes", [])
    threshold = get_settings().adherence_threshold
    tem_compatíveis = any(a.score_aderencia >= threshold for a in avaliacoes)

    return "formatar_saida"  # ambos os caminhos convergem aqui; a lógica de ramificação está dentro de formatar_saida


__all__ = [
    "extrair_criterios",
    "recuperar_documentos",
    "avaliar_candidatos",
    "formatar_saida",
    "rotear_por_aderencia",
]
