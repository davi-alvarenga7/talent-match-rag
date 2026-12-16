"""Schemas Pydantic v2 — contratos tipados para busca e avaliação de candidatos."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class SearchCriteria(BaseModel):
    """Critérios estruturados extraídos da pergunta em linguagem natural."""

    cargo: Optional[str] = Field(
        default=None,
        description="Cargo ou função pretendida (ex.: Desenvolvedor Backend, Data Scientist).",
    )
    tecnologias: List[str] = Field(
        default_factory=list,
        description="Tecnologias, linguagens, frameworks ou ferramentas exigidas.",
    )
    anos_experiencia: Optional[int] = Field(
        default=None,
        description="Anos mínimos de experiência, se mencionados.",
    )
    ingles: Optional[Literal["básico", "intermediário", "avançado", "fluente"]] = Field(
        default=None,
        description="Nível de inglês exigido, se mencionado.",
    )
    senioridade: Optional[Literal["júnior", "pleno", "sênior", "líder", "arquiteto"]] = Field(
        default=None,
        description="Nível de senioridade exigido, se mencionado.",
    )
    areas: List[str] = Field(
        default_factory=list,
        description="Áreas de atuação (ex.: backend, frontend, mobile, data, devops, qa, ux).",
    )
    diferenciais: List[str] = Field(
        default_factory=list,
        description="Critérios diferenciais ou 'nice to have' mencionados.",
    )
    texto_original: str = Field(
        default="",
        description="Pergunta original do usuário.",
    )


class CandidateEvaluation(BaseModel):
    """Avaliação de aderência de um único candidato."""

    nome: str = Field(description="Nome do candidato.")
    arquivo: str = Field(description="Nome do arquivo PDF do currículo.")
    score_aderencia: float = Field(
        description="Score de aderência de 0.0 a 1.0 com base nas evidências do documento.",
    )
    compatibilidade: Literal["alta", "media", "baixa"] = Field(
        description="Classificação de compatibilidade com os critérios da busca.",
    )
    evidencias: List[str] = Field(
        default_factory=list,
        description="Trechos do currículo que sustentam a avaliação.",
    )
    pontos_fortes: List[str] = Field(
        default_factory=list,
        description="Pontos fortes do candidato alinhados aos critérios.",
    )
    lacunas: List[str] = Field(
        default_factory=list,
        description="O que falta no candidato para atender plenamente aos critérios.",
    )
    resumo_execucional: str = Field(
        default="",
        description="Mini-bio executiva para apresentação a clientes (modo Comercial).",
    )
    perguntas_entrevista: List[str] = Field(
        default_factory=list,
        description="Perguntas sugeridas para entrevista (modo RH).",
    )


class EvaluationBatch(BaseModel):
    """Resultado de uma avaliação em lote de candidatos."""

    busca: str = Field(description="Pergunta original do usuário.")
    critérios: SearchCriteria = Field(description="Critérios extraídos da busca.")
    total_encontrados: int = Field(description="Total de candidatos recuperados.")
    compatíveis: List[CandidateEvaluation] = Field(
        default_factory=list,
        description="Candidatos com aderência acima do limite.",
    )
    alternativas: List[CandidateEvaluation] = Field(
        default_factory=list,
        description="Candidatos abaixo do limite (alternativas mais próximas).",
    )
    resumo_geral: str = Field(
        default="",
        description="Resumo narrativo do resultado da busca.",
    )
    perfil: Literal["rh", "comercial"] = Field(
        default="rh",
        description="Perfil de resposta selecionado pelo usuário.",
    )


class GraphState(dict):
    """Estado compartilhado entre os nós do LangGraph (TypedDict compatível)."""

    # Entrada
    pergunta: str
    perfil: Literal["rh", "comercial"]

    # Critérios extraídos
    criterios: SearchCriteria

    # Documentos recuperados (RAG)
    documentos_recuperados: list  # list[Document]
    candidatos_encontrados: list  # list[str] nomes de arquivos

    # Avaliações
    avaliacoes: list  # list[CandidateEvaluation]

    # Resultado final
    resultado: EvaluationBatch
    erro: Optional[str]

    # Controle de fluxo
    passo_atual: str
