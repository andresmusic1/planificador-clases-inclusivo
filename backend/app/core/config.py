import json
from typing import List

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Inclusive Class Planner"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Database — MONGODB_URI (MongoDB Atlas / Render) tiene prioridad sobre el
    # nombre histórico MONGODB_URL; localhost sigue siendo el fallback de
    # desarrollo cuando no se define ninguna variable.
    MONGODB_URL: str = Field(
        default="mongodb://localhost:27017",
        validation_alias=AliasChoices("MONGODB_URI", "MONGODB_URL"),
    )
    DATABASE_NAME: str = "planificador_clases"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS — la variable de entorno CORS_ORIGINS (o la histórica ALLOWED_HOSTS)
    # es una cadena separada por comas (también se acepta un array JSON);
    # localhost sigue siendo el fallback de desarrollo. Se tipa como `str` a
    # propósito: pydantic-settings v2 decodifica como JSON las anotaciones
    # complejas (List[str]) ANTES de correr los validadores de campo, así que
    # el parseo a lista ocurre en la propiedad `cors_origins` (la usa main.py).
    ALLOWED_HOSTS: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        validation_alias=AliasChoices("CORS_ORIGINS", "ALLOWED_HOSTS"),
    )

    # AI Services
    OPENAI_API_KEY: str = ""

    @property
    def cors_origins(self) -> List[str]:
        """Convierte CORS_ORIGINS/ALLOWED_HOSTS en la lista que usa CORSMiddleware."""
        value = (self.ALLOWED_HOSTS or "").strip()
        if not value:
            return []
        if value.startswith("["):
            return json.loads(value)
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    class Config:
        env_file = ".env"


settings = Settings()