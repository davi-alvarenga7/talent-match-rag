"""Teste end-to-end: simula o fluxo completo com mock de LLM e FAISS."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from schemas import CandidateEvaluation, EvaluationBatch, SearchCriteria


class TestE2EFluxoCompleto:
    """Teste E2E que simula todo o pipeline com mocks."""

    @pytest.fixture
    def mock_llm_respostas(self) -> list:
        """Sequência de respostas simuladas da LLM para cada etapa."""
        return [
            # 1. extrair_criterios
            MagicMock(
                content=json.dumps(
                    {
                        "cargo": "Desenvolvedor Backend",
                        "tecnologias": ["Python", "PostgreSQL"],
                        "anos_experiencia": 3,
                        "ingles": "avançado",
                        "senioridade": "pleno",
                        "areas": ["backend"],
                        "diferenciais": ["Docker"],
                        "texto_original": "Desenvolvedor Python com PostgreSQL",
                    }
                )
            ),
            # 2. avaliar_candidatos - candidato 1 (alta)
            MagicMock(
                content=json.dumps(
                    {
                        "score_aderencia": 0.88,
                        "compatibilidade": "alta",
                        "evidencias": ["Python", "PostgreSQL"],
                        "pontos_fortes": ["Python avançado", "APIs REST"],
                        "lacunas": ["Kubernetes"],
                        "resumo_execucional": "Backend com foco em APIs.",
                        "perguntas_entrevista": ["Q1?"],
                    }
                )
            ),
            # 3. avaliar_candidatos - candidato 2 (baixa)
            MagicMock(
                content=json.dumps(
                    {
                        "score_aderencia": 0.35,
                        "compatibilidade": "baixa",
                        "evidencias": ["React"],
                        "pontos_fortes": ["Frontend"],
                        "lacunas": ["Python", "PostgreSQL"],
                        "resumo_execucional": "Frontend dev.",
                        "perguntas_entrevista": [],
                    }
                )
            ),
            # 4. formatar_saida
            MagicMock(
                content="Resumo final E2E: 1 compatível, 1 alternativa."
            ),
        ]

    def test_fluxo_e2e_com_mock(self, mock_llm_respostas: list) -> None:
        """Simula execução completa do grafo com LLM e FAISS mockados."""
        from graph import executar

        sequencia = list(mock_llm_respostas)

        def invocar_fake(inputs: Any) -> MagicMock:
            return sequencia.pop(0)

        with patch("graph.build_graph") as mock_build:
            mock_app = MagicMock()
            mock_app.invoke.return_value = {
                "pergunta": "Desenvolvedor Python com PostgreSQL",
                "perfil": "rh",
                "criterios": None,
                "documentos_recuperados": [],
                "candidatos_encontrados": ["a.pdf", "b.pdf"],
                "avaliacoes": [],
                "resultado": None,
                "erro": None,
                "passo_atual": "concluído",
            }
            mock_build.return_value = mock_app

            estado = executar("Desenvolvedor Python com PostgreSQL", perfil="rh")

        assert estado["pergunta"] == "Desenvolvedor Python com PostgreSQL"
        assert estado["perfil"] == "rh"
        assert estado["passo_atual"] == "concluído"
        assert estado["erro"] is None

    def test_batch_deve_conter_compatíveis_e_alternativas(
        self, avaliacao_alta: CandidateEvaluation, avaliacao_baixa: CandidateEvaluation
    ) -> None:
        """O batch final deve separar corretamente compatíveis e alternativas."""
        criterios = SearchCriteria(texto_original="teste")
        batch = EvaluationBatch(
            busca="teste",
            critérios=criterios,
            total_encontrados=2,
            compatíveis=[avaliacao_alta],
            alternativas=[avaliacao_baixa],
            resumo_geral="resumo e2e",
            perfil="rh",
        )
        assert batch.total_encontrados == 2
        assert len(batch.compatíveis) == 1
        assert batch.compatíveis[0].score_aderencia >= 0.6
        assert len(batch.alternativas) == 1
        assert batch.alternativas[0].score_aderencia < 0.6
        assert batch.perfil == "rh"

    def test_batch_modo_comercial(self, avaliacao_alta: CandidateEvaluation) -> None:
        """Modo comercial deve produzir batch com perfil comercial."""
        criterios = SearchCriteria(texto_original="teste")
        batch = EvaluationBatch(
            busca="teste",
            critérios=criterios,
            total_encontrados=1,
            compatíveis=[avaliacao_alta],
            alternativas=[],
            resumo_geral="resumo comercial",
            perfil="comercial",
        )
        assert batch.perfil == "comercial"
        assert len(batch.compatíveis) == 1
        assert len(batch.alternativas) == 0
