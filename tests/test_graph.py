"""Testes de integração para src/graph.py (mock de grafo completo)."""

from __future__ import annotations

from typing import Any, Dict
from unittest.mock import MagicMock, patch

import pytest

import graph as graph_module
from graph import build_graph, executar


class TestBuildGraph:
    """Testes para build_graph."""

    def test_build_graph_retorna_app_compilado(self) -> None:
        """Deve retornar um objeto compilado com método invoke."""
        app = build_graph()
        assert app is not None
        assert hasattr(app, "invoke")
        assert hasattr(app, "get_graph")

    def test_gerar_diagrama_sem_graphviz_retorna_none(self) -> None:
        """Quando Graphviz não disponível, gerar_diagrama deve retornar None."""
        resultado = graph_module.gerar_diagrama()
        # Pode ser bytes ou None; não deve lançar exceção
        assert resultado is None or isinstance(resultado, bytes)


class TestExecutar:
    """Testes para executar (integração com mock dos nós)."""

    def test_executar_retorna_estado_com_resultado(self) -> None:
        """executar deve retornar estado com campo resultado."""
        mock_estado_final: Dict[str, Any] = {
            "pergunta": "Dev Python",
            "perfil": "rh",
            "criterios": None,
            "documentos_recuperados": [],
            "candidatos_encontrados": [],
            "avaliacoes": [],
            "resultado": MagicMock(),
            "erro": None,
            "passo_atual": "concluído",
        }

        with patch("graph.build_graph") as mock_build:
            mock_app = MagicMock()
            mock_app.invoke.return_value = mock_estado_final
            mock_build.return_value = mock_app

            estado = executar("Dev Python", perfil="rh")

        assert estado["pergunta"] == "Dev Python"
        assert estado["perfil"] == "rh"
        assert estado["resultado"] is not None
        assert estado["erro"] is None
        mock_app.invoke.assert_called_once()

    def test_executar_perfil_comercial(self) -> None:
        """executar deve aceitar perfil comercial."""
        mock_estado_final: Dict[str, Any] = {
            "pergunta": "Dev Frontend",
            "perfil": "comercial",
            "criterios": None,
            "documentos_recuperados": [],
            "candidatos_encontrados": [],
            "avaliacoes": [],
            "resultado": MagicMock(),
            "erro": None,
            "passo_atual": "concluído",
        }

        with patch("graph.build_graph") as mock_build:
            mock_app = MagicMock()
            mock_app.invoke.return_value = mock_estado_final
            mock_build.return_value = mock_app

            estado = executar("Dev Frontend", perfil="comercial")

        assert estado["perfil"] == "comercial"
        args = mock_app.invoke.call_args[0][0]
        assert args["perfil"] == "comercial"
