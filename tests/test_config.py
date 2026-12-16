"""Testes unitarios para src/config.py."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

from config import Settings, build_llm


class TestSettings:
    """Testes da classe Settings."""

    def test_valores_padrao(self) -> None:
        """Valores padrao devem ser carregados quando nao ha variaveis de ambiente."""
        with patch.dict(os.environ, {}, clear=True):
            s = Settings()
            assert s.openrouter_model == "openrouter/auto"
            assert s.temperature == 0.1
            assert s.top_k == 10
            assert s.adherence_threshold == 0.6
            assert s.base_url == "https://openrouter.ai/api/v1"

    def test_is_configured_false_sem_chave(self) -> None:
        """is_configured deve retornar False quando nao ha chave."""
        with patch.dict(os.environ, {}, clear=True):
            s = Settings()
            assert s.is_configured is False

    def test_is_configured_true_com_chave(self) -> None:
        """is_configured deve retornar True quando ha chave."""
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test-123"}, clear=True):
            s = Settings()
            assert s.is_configured is True
            assert s.openrouter_api_key == "sk-test-123"

    def test_carrega_variaveis_ambiente(self) -> None:
        """Devem carregar valores customizados do ambiente."""
        env = {
            "OPENROUTER_API_KEY": "sk-abc",
            "OPENROUTER_MODEL": "openrouter/mistral",
            "LLM_TEMPERATURE": "0.7",
            "TOP_K": "20",
            "ADHERENCE_THRESHOLD": "0.8",
        }
        with patch.dict(os.environ, env, clear=True):
            s = Settings()
            assert s.openrouter_api_key == "sk-abc"
            assert s.openrouter_model == "openrouter/mistral"
            assert s.temperature == 0.7
            assert s.top_k == 20
            assert s.adherence_threshold == 0.8


class TestBuildLLM:
    """Testes para build_llm."""

    def test_build_llm_valores_padrao(self) -> None:
        """Deve criar ChatOpenAI com configuracao padrao."""
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test"}, clear=True):
            llm = build_llm()
            assert llm.model == "openrouter/auto"
            assert llm.temperature == 0.1

    def test_build_llm_sobrescreve_parametros(self) -> None:
        """Deve permitir sobrescrever modelo, temperatura e chave."""
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-env"}, clear=True):
            llm = build_llm(
                model="openrouter/claude",
                temperature=0.5,
                api_key="sk-override",
            )
            assert llm.model == "openrouter/claude"
            assert llm.temperature == 0.5

    def test_build_llm_usa_chave_ambiente_quando_nao_informada(self) -> None:
        """Quando api_key nao e informada, usa a do ambiente."""
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-env"}, clear=True):
            llm = build_llm()
            assert llm.model == "openrouter/auto"
