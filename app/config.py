"""Configurações lidas de variáveis de ambiente (ou do arquivo .env).

Por que assim? Segredos (senha do banco, chave de API) nunca ficam no código.
Cada ambiente (seu PC, CI, produção) define os seus valores.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./portal.db"
    anthropic_api_key: str = ""
    llm_model: str = "claude-opus-5-5"


@lru_cache
def get_settings() -> Settings:
    return Settings()
