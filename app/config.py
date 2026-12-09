from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuracion cargada desde variables de entorno o archivo .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(..., min_length=10)
    gemini_model: str = Field(default="gemini-3.5-flash-lite", min_length=3)
    bastion_api_key: str = Field(..., min_length=12)
    app_env: str = Field(default="development")


def get_settings() -> Settings:
    """Instancia la configuracion validando que existan las claves requeridas."""
    return Settings()
