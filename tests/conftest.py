"""Fixtures compartilhadas para todos os testes do TalentMatch AI."""

from __future__ import annotations

import os
import sys
import tempfile
from typing import Any, Dict, List

import pytest

# Garante importação do pacote src
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
for p in (PROJECT_ROOT, SRC_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from config import Settings, build_llm  # noqa: E402
from schemas import (  # noqa: E402
    CandidateEvaluation,
    EvaluationBatch,
    SearchCriteria,
)
from state import GraphState  # noqa: E402


@pytest.fixture
def tmp_dirs() -> Dict[str, str]:
    """Cria diretórios temporários para dados e vectorstore."""
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = os.path.join(tmp, "data", "curriculos")
        vs_dir = os.path.join(tmp, "vectorstore")
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(vs_dir, exist_ok=True)
        yield {"data": data_dir, "vectorstore": vs_dir, "root": tmp}


@pytest.fixture
def settings() -> Settings:
    """Configurações de teste (sem chave de API real)."""
    return Settings()


@pytest.fixture
def criterios_exemplo() -> SearchCriteria:
    """Critérios de busca de exemplo."""
    return SearchCriteria(
        cargo="Desenvolvedor Backend",
        tecnologias=["Python", "PostgreSQL", "APIs REST"],
        anos_experiencia=3,
        ingles="avançado",
        senioridade="pleno",
        areas=["backend"],
        diferenciais=["Docker", "AWS"],
        texto_original="Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado",
    )


@pytest.fixture
def avaliacao_alta() -> CandidateEvaluation:
    """Avaliação de candidato com alta aderência."""
    return CandidateEvaluation(
        nome="Ana Silva",
        arquivo="01_ana_silva_backend.pdf",
        score_aderencia=0.85,
        compatibilidade="alta",
        evidencias=["4 anos de experiência com Python e FastAPI", "PostgreSQL avançado"],
        pontos_fortes=["Python avançado", "APIs REST com FastAPI", "Inglês avançado"],
        lacunas=["Kubernetes não mencionado"],
        resumo_execucional="Engenheira de backend com foco em APIs REST e PostgreSQL.",
        perguntas_entrevista=[
            "Explique sua experiência com Docker?",
            "Como você modela bancos PostgreSQL?",
        ],
    )


@pytest.fixture
def avaliacao_media() -> CandidateEvaluation:
    """Avaliação de candidato com aderência média."""
    return CandidateEvaluation(
        nome="Bruno Costa",
        arquivo="02_bruno_costa_frontend.pdf",
        score_aderencia=0.55,
        compatibilidade="media",
        evidencias=["React e TypeScript"],
        pontos_fortes=["Frontend sênior"],
        lacunas=["Não tem experiência com Python", "Não tem PostgreSQL"],
        resumo_execucional="Desenvolvedor frontend focado em React.",
        perguntas_entrevista=[],
    )


@pytest.fixture
def avaliacao_baixa() -> CandidateEvaluation:
    """Avaliação de candidato com baixa aderência."""
    return CandidateEvaluation(
        nome="Helena Rocha",
        arquivo="07_helena_rocha_ux.pdf",
        score_aderencia=0.20,
        compatibilidade="baixa",
        evidencias=["Figma"],
        pontos_fortes=["UX/UI Design"],
        lacunas=["Não é desenvolvedora backend", "Não tem Python nem PostgreSQL"],
        resumo_execucional="Designer de produtos digitais.",
        perguntas_entrevista=[],
    )


@pytest.fixture
def lote_avaliacoes(
    avaliacao_alta: CandidateEvaluation,
    avaliacao_media: CandidateEvaluation,
    avaliacao_baixa: CandidateEvaluation,
) -> List[CandidateEvaluation]:
    """Lista de avaliações ordenadas por score."""
    return [avaliacao_alta, avaliacao_media, avaliacao_baixa]


@pytest.fixture
def batch_rh(
    lote_avaliacoes: List[CandidateEvaluation], criterios_exemplo: SearchCriteria
) -> EvaluationBatch:
    """EvaluationBatch em modo RH."""
    return EvaluationBatch(
        busca=criterios_exemplo.texto_original,
        critérios=criterios_exemplo,
        total_encontrados=len(lote_avaliacoes),
        compatíveis=[a for a in lote_avaliacoes if a.score_aderencia >= 0.6],
        alternativas=[a for a in lote_avaliacoes if a.score_aderencia < 0.6],
        resumo_geral="Resumo de teste modo RH.",
        perfil="rh",
    )


@pytest.fixture
def batch_comercial(
    lote_avaliacoes: List[CandidateEvaluation], criterios_exemplo: SearchCriteria
) -> EvaluationBatch:
    """EvaluationBatch em modo Comercial."""
    return EvaluationBatch(
        busca=criterios_exemplo.texto_original,
        critérios=criterios_exemplo,
        total_encontrados=len(lote_avaliacoes),
        compatíveis=[a for a in lote_avaliacoes if a.score_aderencia >= 0.6],
        alternativas=[a for a in lote_avaliacoes if a.score_aderencia < 0.6],
        resumo_geral="Resumo de teste modo Comercial.",
        perfil="comercial",
    )


@pytest.fixture
def estado_inicial() -> GraphState:
    """Estado inicial do grafo para testes."""
    return {
        "pergunta": "Desenvolvedor Python com PostgreSQL",
        "perfil": "rh",
        "criterios": None,
        "documentos_recuperados": [],
        "candidatos_encontrados": [],
        "avaliacoes": [],
        "resultado": None,
        "erro": None,
        "passo_atual": "iniciado",
    }
