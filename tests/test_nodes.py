"""Testes unitarios para src/nodes.py (com mock de LLM e FAISS)."""

from __future__ import annotations

import json
from typing import Any, Dict, List
from unittest.mock import MagicMock, patch

import pytest

from langchain_core.documents import Document
from langchain_core.runnables import Runnable

from nodes import (
    avaliar_candidatos,
    extrair_criterios,
    formatar_saida,
    recuperar_documentos,
    rotear_por_aderencia,
)
from schemas import CandidateEvaluation, EvaluationBatch, SearchCriteria


class FakeLLM(Runnable):
    """Fake LLM que suporta o operador | (prompt | llm) como uma chain real."""

    def __init__(self, conteudo_resposta: str):
        self.conteudo_resposta = conteudo_resposta

    def invoke(self, inputs: Any, config: Any = None, **kwargs: Any) -> MagicMock:
        mock_resposta = MagicMock()
        mock_resposta.content = self.conteudo_resposta
        return mock_resposta

    def __or__(self, prompt: Any) -> "FakeChain":
        return FakeChain(self.conteudo_resposta)


class FakeChain:
    """Fake chain LLM com metodo invoke."""

    def __init__(self, conteudo_resposta: str):
        self.conteudo_resposta = conteudo_resposta

    def invoke(self, inputs: Any) -> MagicMock:
        mock_resposta = MagicMock()
        mock_resposta.content = self.conteudo_resposta
        return mock_resposta


class FakeLLMSequencia(Runnable):
    """Fake LLM que retorna uma sequencia de respostas (para multiplas chamadas)."""

    def __init__(self, sequencia: List[str]):
        self.sequencia = list(sequencia)
        self._idx = 0

    def invoke(self, inputs: Any, config: Any = None, **kwargs: Any) -> MagicMock:
        conteudo = self.sequencia[self._idx]
        self._idx += 1
        mock_resposta = MagicMock()
        mock_resposta.content = conteudo
        return mock_resposta

    def __or__(self, prompt: Any) -> "FakeChainSequencia":
        return FakeChainSequencia(self.sequencia, self._idx)


class FakeChainSequencia:
    def __init__(self, sequencia: List[str], idx: int):
        self.sequencia = sequencia
        self._idx = idx

    def invoke(self, inputs: Any) -> MagicMock:
        conteudo = self.sequencia[self._idx]
        self._idx += 1
        mock_resposta = MagicMock()
        mock_resposta.content = conteudo
        return mock_resposta


class TestExtrairCriterios:
    """Testes para o no extrair_criterios."""

    def test_extrai_criterios_com_sucesso(self, criterios_exemplo: SearchCriteria) -> None:
        """Deve retornar criterios extraidos quando LLM retorna JSON valido."""
        estado: Dict[str, Any] = {
            "pergunta": "Dev Python com PostgreSQL",
            "perfil": "rh",
        }

        json_resposta = criterios_exemplo.model_dump_json()

        with patch("nodes.build_llm", return_value=FakeLLM(json_resposta)):
            resultado = extrair_criterios(estado)

        assert resultado["passo_atual"] == "critérios extraídos"
        assert resultado["criterios"].cargo == criterios_exemplo.cargo
        assert resultado["criterios"].texto_original == estado["pergunta"]

    def test_extrair_criterios_fallback_json(self) -> None:
        """Deve fazer fallback para json.loads quando model_validate_json falhar."""
        estado = {"pergunta": "busca", "perfil": "rh"}

        json_resposta = '{"cargo": null, "tecnologias": ["Python"], "texto_original": "busca"}'

        with patch("nodes.build_llm", return_value=FakeLLM(json_resposta)):
            resultado = extrair_criterios(estado)

        assert resultado["criterios"].tecnologias == ["Python"]


class TestRecuperarDocumentos:
    """Testes para o no recuperar_documentos."""

    def test_recupera_documentos_e_arquivos(
        self, criterios_exemplo: SearchCriteria, tmp_dirs
    ) -> None:
        """Deve retornar documentos recuperados e lista de arquivos unicos."""
        estado: Dict[str, Any] = {
            "pergunta": "Dev Python",
            "perfil": "rh",
            "criterios": criterios_exemplo,
        }

        docs = [
            Document(page_content="texto A", metadata={"arquivo": "a.pdf"}),
            Document(page_content="texto B", metadata={"arquivo": "b.pdf"}),
            Document(page_content="texto C", metadata={"arquivo": "a.pdf"}),
        ]

        mock_indice = MagicMock()
        mock_retriever = MagicMock()
        mock_retriever.invoke.return_value = docs
        mock_indice.as_retriever.return_value = mock_retriever

        with patch("nodes.carregar_ou_construir_indice", return_value=mock_indice):
            with patch("nodes.get_settings") as mock_settings:
                mock_settings.return_value.top_k = 10
                resultado = recuperar_documentos(estado)

        assert resultado["passo_atual"] == "documentos recuperados"
        assert len(resultado["documentos_recuperados"]) == 3
        assert resultado["candidatos_encontrados"] == ["a.pdf", "b.pdf"]


class TestAvaliarCandidatos:
    """Testes para o no avaliar_candidatos."""

    def test_avalia_candidatos_com_sucesso(
        self, criterios_exemplo: SearchCriteria
    ) -> None:
        """Deve retornar avaliacoes ordenadas por score."""
        estado: Dict[str, Any] = {
            "pergunta": "busca",
            "perfil": "rh",
            "criterios": criterios_exemplo,
            "documentos_recuperados": [
                Document(page_content="Python e PostgreSQL", metadata={"arquivo": "a.pdf"}),
                Document(page_content="React e TypeScript", metadata={"arquivo": "b.pdf"}),
            ],
        }

        json_alta = json.dumps(
            {
                "score_aderencia": 0.9,
                "compatibilidade": "alta",
                "evidencias": ["Python"],
                "pontos_fortes": ["Python"],
                "lacunas": [],
                "resumo_execucional": "Resumo A",
                "perguntas_entrevista": ["Q?"],
            }
        )
        json_baixa = json.dumps(
            {
                "score_aderencia": 0.3,
                "compatibilidade": "baixa",
                "evidencias": [],
                "pontos_fortes": [],
                "lacunas": ["Python"],
                "resumo_execucional": "Resumo B",
                "perguntas_entrevista": [],
            }
        )

        with patch(
            "nodes.build_llm", return_value=FakeLLMSequencia([json_alta, json_baixa])
        ):
            resultado = avaliar_candidatos(estado)

        assert resultado["passo_atual"] == "candidatos avaliados"
        avaliacoes = resultado["avaliacoes"]
        assert len(avaliacoes) == 2
        # Ordenado por score decrescente; o nome eh o arquivo sem .pdf e em title case
        assert avaliacoes[0].nome == "A"
        assert avaliacoes[0].score_aderencia == 0.9
        assert avaliacoes[1].nome == "B"
        assert avaliacoes[1].score_aderencia == 0.3

    def test_avaliacao_fallback_em_erro_parse(
        self, criterios_exemplo: SearchCriteria
    ) -> None:
        """Deve retornar avaliacao de fallback quando JSON for invalido."""
        estado: Dict[str, Any] = {
            "pergunta": "busca",
            "perfil": "rh",
            "criterios": criterios_exemplo,
            "documentos_recuperados": [
                Document(page_content="texto", metadata={"arquivo": "x.pdf"}),
            ],
        }

        with patch("nodes.build_llm", return_value=FakeLLM("json invalido aqui")):
            resultado = avaliar_candidatos(estado)

        avaliacoes = resultado["avaliacoes"]
        assert len(avaliacoes) == 1
        assert avaliacoes[0].score_aderencia == 0.0
        assert avaliacoes[0].compatibilidade == "baixa"
        assert "Não foi possível avaliar" in avaliacoes[0].lacunas[0]


class TestFormatarSaida:
    """Testes para o no formatar_saida."""

    def test_formata_saida_modo_rh(
        self,
        criterios_exemplo: SearchCriteria,
        avaliacao_alta: CandidateEvaluation,
        avaliacao_baixa: CandidateEvaluation,
    ) -> None:
        """Deve separar compativeis e alternativas conforme threshold."""
        estado: Dict[str, Any] = {
            "pergunta": "busca",
            "perfil": "rh",
            "criterios": criterios_exemplo,
            "avaliacoes": [avaliacao_alta, avaliacao_baixa],
        }

        with patch(
            "nodes.build_llm",
            return_value=FakeLLM("Resumo formatado RH"),
        ):
            resultado = formatar_saida(estado)

        assert resultado["passo_atual"] == "concluído"
        assert resultado["erro"] is None
        batch = resultado["resultado"]
        assert isinstance(batch, EvaluationBatch)
        assert batch.perfil == "rh"
        assert len(batch.compatíveis) == 1  # avaliacao_alta (0.85 >= 0.6)
        assert len(batch.alternativas) == 1  # avaliacao_baixa (0.20 < 0.6)
        assert batch.resumo_geral == "Resumo formatado RH"

    def test_formata_saida_modo_comercial(
        self, criterios_exemplo: SearchCriteria, avaliacao_alta: CandidateEvaluation
    ) -> None:
        """Deve funcionar no modo Comercial."""
        estado: Dict[str, Any] = {
            "pergunta": "busca",
            "perfil": "comercial",
            "criterios": criterios_exemplo,
            "avaliacoes": [avaliacao_alta],
        }

        with patch(
            "nodes.build_llm",
            return_value=FakeLLM("Resumo comercial"),
        ):
            resultado = formatar_saida(estado)

        batch = resultado["resultado"]
        assert batch.perfil == "comercial"
        assert len(batch.compatíveis) == 1


class TestRotearPorAderencia:
    """Testes para a funcao de roteamento condicional."""

    def test_retorna_formatar_saida_sempre(self) -> None:
        """O roteamento deve convergir para formatar_saida."""
        estado = {"avaliacoes": []}
        destino = rotear_por_aderencia(estado)
        assert destino == "formatar_saida"

    def test_rotear_com_avaliacoes(self, lote_avaliacoes: List[CandidateEvaluation]) -> None:
        """Deve retornar formatar_saida independentemente dos scores."""
        estado = {"avaliacoes": lote_avaliacoes}
        assert rotear_por_aderencia(estado) == "formatar_saida"
