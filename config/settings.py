import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    APP_NAME: str = "BankOps AI"
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    # Database
    DB_CONNECTION: str = "postgresql"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_DATABASE: str = "bankops_db"
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_SQLITE_PATH: str = "bankops.db"

    # Vector store
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "bank_policies"
    QDRANT_IN_MEMORY: bool = True

    # Embedding
    EMBEDDING_PROVIDER: str = "local"
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    # LLM
    LLM_PROVIDER: str = "mock"
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    # RAG
    RETRIEVAL_TOP_K: int = 5
    RERANK_TOP_K: int = 3
    SIMILARITY_THRESHOLD: float = 0.3
    HYBRID_ALPHA: float = 0.5
    RERANK_ENABLED: bool = False

    # Security
    AUTH_ENABLED: bool = True
    DEFAULT_USER_ROLE: str = "customer_support"

# Global settings instance
settings = Settings()
