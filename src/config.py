"""Configuração central do TalentMatch AI.

Carrega variáveis de ambiente (.env local ou st.secrets em produção) e expõe
a factory do ChatOpenAI configurada para a API do OpenRouter.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Carrega .env local se existir (ignorado se as variáveis já estiverem no ambiente)
load_dotenv()


class Settings:
    """Configurações lidas do ambiente / secrets."""

    def __init__(self) -> None:
        self.openrouter_api_key: Optional[str] = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_model: str = os.getenv("OPENROUTER_MODEL", "openrouter/auto")
        self.temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
        self.top_k: int = int(os.getenv("TOP_K", "10"))
        self.adherence_threshold: float = float(os.getenv("ADHERENCE_THRESHOLD", "0.6"))

    @property
    def base_url(self) -> str:
        return "https://openrouter.ai/api/v1"

    @property
    def is_configured(self) -> bool:
        return bool(self.openrouter_api_key and self.openrouter_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


def build_llm(
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    api_key: Optional[str] = None,
) -> ChatOpenAI:
    """Constrói um ChatOpenAI apontando para a OpenRouter.

    Permite sobrescrever modelo, temperatura e chave (útil para o campo opcional
    da barra lateral do Streamlit).
    """
    settings = get_settings()
    return ChatOpenAI(
        base_url=settings.base_url,
        api_key=api_key or settings.openrouter_api_key,
        model=model or settings.openrouter_model,
        temperature=temperature if temperature is not None else settings.temperature,
        timeout=60,
        max_retries=2,
    )
