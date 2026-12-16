"""Definição do GraphState (TypedDict) do LangGraph.

Estado compartilhado entre todos os nós do grafo de orquestração do TalentMatch AI.
"""

from __future__ import annotations

from typing import List, Literal, Optional, TypedDict

from langchain_core.documents import Document

from schemas import CandidateEvaluation, SearchCriteria


class GraphState(TypedDict, total=False):
    """Estado do grafo LangGraph.

    Campos de entrada:
        pergunta: pergunta em linguagem natural do usuário.
        perfil: "rh" (triagem/entrevista) ou "comercial" (mini-bios executivas).

    Campos de processamento:
        criterios: critérios estruturados extraídos da pergunta.
        documentos_recuperados: chunks recuperados pelo RAG (FAISS).
        candidatos_encontrados: nomes de arquivos de currículos recuperados.
        avaliacoes: lista de CandidateEvaluation geradas pelos nós de avaliação.

    Campos de saída:
        resultado: EvaluationBatch final.
        erro: mensagem de erro, se houver.
        passo_atual: etapa atual do grafo (para log/exibição na UI).
    """

    # Entrada
    pergunta: str
    perfil: Literal["rh", "comercial"]

    # Critérios extraídos
    criterios: SearchCriteria

    # Documentos recuperados (RAG)
    documentos_recuperados: List[Document]
    candidatos_encontrados: List[str]

    # Avaliações
    avaliacoes: List[CandidateEvaluation]

    # Resultado final
    resultado: "EvaluationBatch"
    erro: Optional[str]

    # Controle de fluxo
    passo_atual: str


# Importação tardia para evitar referência circular na anotação acima
from schemas import EvaluationBatch  # noqa: E402

GraphState.__annotations__["resultado"] = EvaluationBatch  # type: ignore[assignment]
