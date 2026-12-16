"""Testes unitários para src/schemas.py."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from schemas import CandidateEvaluation, EvaluationBatch, SearchCriteria


class TestSearchCriteria:
    """Testes do schema SearchCriteria."""

    def test_criacao_minima(self) -> None:
        """Deve criar com apenas texto_original."""
        c = SearchCriteria(texto_original="busca qualquer")
        assert c.cargo is None
        assert c.tecnologias == []
        assert c.anos_experiencia is None
        assert c.ingles is None
        assert c.senioridade is None
        assert c.areas == []
        assert c.diferenciais == []
        assert c.texto_original == "busca qualquer"

    def test_criacao_completa(self) -> None:
        """Deve criar com todos os campos preenchidos."""
        c = SearchCriteria(
            cargo="Dev Backend",
            tecnologias=["Python", "PostgreSQL"],
            anos_experiencia=5,
            ingles="avançado",
            senioridade="sênior",
            areas=["backend", "data"],
            diferenciais=["Docker"],
            texto_original="busca completa",
        )
        assert c.cargo == "Dev Backend"
        assert c.tecnologias == ["Python", "PostgreSQL"]
        assert c.anos_experiencia == 5
        assert c.ingles == "avançado"
        assert c.senioridade == "sênior"
        assert c.areas == ["backend", "data"]
        assert c.diferenciais == ["Docker"]

    def test_model_dump_json(self) -> None:
        """model_dump_json deve serializar corretamente."""
        c = SearchCriteria(
            cargo="Dev", tecnologias=["Python"], texto_original="x"
        )
        json_str = c.model_dump_json()
        assert '"cargo":"Dev"' in json_str
        assert '"texto_original":"x"' in json_str


class TestCandidateEvaluation:
    """Testes do schema CandidateEvaluation."""

    def test_criacao_valida(self) -> None:
        """Deve criar avaliação com todos os campos."""
        e = CandidateEvaluation(
            nome="Ana",
            arquivo="01_ana.pdf",
            score_aderencia=0.9,
            compatibilidade="alta",
            evidencias=["Python"],
            pontos_fortes=["Python"],
            lacunas=["Docker"],
            resumo_execucional="Resumo.",
            perguntas_entrevista=["Q1?"],
        )
        assert e.nome == "Ana"
        assert e.score_aderencia == 0.9
        assert e.compatibilidade == "alta"

    def test_score_fora_do_intervalo_nao_bloqueia(self) -> None:
        """Pydantic não restringe score a [0,1] por padrão (validação de negócio está nos nós)."""
        e = CandidateEvaluation(
            nome="X", arquivo="x.pdf", score_aderencia=1.5, compatibilidade="alta"
        )
        assert e.score_aderencia == 1.5

    def test_compatibilidade_valores_validos(self) -> None:
        """compatibilidade deve aceitar alta, media, baixa."""
        for val in ("alta", "media", "baixa"):
            e = CandidateEvaluation(
                nome="X", arquivo="x.pdf", score_aderencia=0.5, compatibilidade=val
            )
            assert e.compatibilidade == val


class TestEvaluationBatch:
    """Testes do schema EvaluationBatch."""

    def test_criacao_completa(self, criterios_exemplo, avaliacao_alta, avaliacao_media) -> None:
        """Deve criar lote completo."""
        b = EvaluationBatch(
            busca="busca x",
            critérios=criterios_exemplo,
            total_encontrados=2,
            compatíveis=[avaliacao_alta],
            alternativas=[avaliacao_media],
            resumo_geral="resumo",
            perfil="rh",
        )
        assert b.busca == "busca x"
        assert b.total_encontrados == 2
        assert len(b.compatíveis) == 1
        assert len(b.alternativas) == 1
        assert b.perfil == "rh"

    def test_perfil_comercial(self, criterios_exemplo) -> None:
        """Deve aceitar perfil comercial."""
        b = EvaluationBatch(
            busca="x",
            critérios=criterios_exemplo,
            total_encontrados=0,
            compatíveis=[],
            alternativas=[],
            resumo_geral="r",
            perfil="comercial",
        )
        assert b.perfil == "comercial"
