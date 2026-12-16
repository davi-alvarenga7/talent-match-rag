"""Compilação do StateGraph do LangGraph e exportação do diagrama."""

from __future__ import annotations

import os
from typing import Optional

from langgraph.graph import StateGraph, END

from config import get_settings
from nodes import (
    avaliar_candidatos,
    extrair_criterios,
    formatar_saida,
    recuperar_documentos,
    rotear_por_aderencia,
)
from state import GraphState


def build_graph() -> StateGraph:
    """Constrói e compila o grafo de orquestração do TalentMatch AI.

    Fluxo:
        extrair_criterios -> recuperar_documentos -> avaliar_candidatos -> formatar_saida -> END
    """
    workflow = StateGraph(GraphState)

    workflow.add_node("extrair_criterios", extrair_criterios)
    workflow.add_node("recuperar_documentos", recuperar_documentos)
    workflow.add_node("avaliar_candidatos", avaliar_candidatos)
    workflow.add_node("formatar_saida", formatar_saida)

    workflow.set_entry_point("extrair_criterios")

    workflow.add_edge("extrair_criterios", "recuperar_documentos")
    workflow.add_edge("recuperar_documentos", "avaliar_candidatos")
    workflow.add_edge("avaliar_candidatos", "formatar_saida")
    workflow.add_edge("formatar_saida", END)

    return workflow.compile()


def executar(pergunta: str, perfil: str = "rh") -> dict:
    """Executa o grafo para uma pergunta e perfil dados.

    Retorna o estado final (dict) contendo o campo 'resultado' com o EvaluationBatch.
    """
    app = build_graph()
    estado_inicial: GraphState = {
        "pergunta": pergunta,
        "perfil": perfil,  # type: ignore[dict-item]
        "criterios": None,  # type: ignore[dict-item]
        "documentos_recuperados": [],
        "candidatos_encontrados": [],
        "avaliacoes": [],
        "resultado": None,  # type: ignore[dict-item]
        "erro": None,
        "passo_atual": "iniciado",
    }
    return app.invoke(estado_inicial)


def gerar_diagrama(caminho_saida: Optional[str] = None) -> Optional[bytes]:
    """Gera o diagrama do grafo (PNG) se o Graphviz estiver disponível."""
    try:
        app = build_graph()
        png_bytes = app.get_graph().draw_mermaid_png()
        if caminho_saida:
            os.makedirs(os.path.dirname(caminho_saida) or ".", exist_ok=True)
            with open(caminho_saida, "wb") as f:
                f.write(png_bytes)
        return png_bytes
    except Exception:
        return None


if __name__ == "__main__":
    # Teste rápido do grafo
    resultado = executar(
        "Desenvolvedor Python com APIs REST, PostgreSQL e inglês avançado",
        perfil="rh",
    )
    batch = resultado.get("resultado")
    if batch:
        print(f"Busca: {batch['busca']}")
        print(f"Total encontrados: {batch['total_encontrados']}")
        print(f"Compatíveis: {len(batch['compatíveis'])}")
        print(f"Alternativas: {len(batch['alternativas'])}")
        print(f"\nResumo:\n{batch['resumo_geral']}")
