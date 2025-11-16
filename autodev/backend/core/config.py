"""
Configuration management for AutoDev
"""

from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings"""

    # Environment
    ENVIRONMENT: str = "development"

    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "AutoDev"

    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8501"]

    # LLM Settings
    LLM_PROVIDER: str = "openai"  # openai, anthropic, local
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    ANTHROPIC_MODEL: str = "claude-3-sonnet-20240229"

    # Local model settings (for CodeLlama, DeepSeek-Coder, etc.)
    LOCAL_MODEL_PATH: str = ""
    LOCAL_MODEL_NAME: str = "codellama"

    # Embedding Settings
    EMBEDDING_PROVIDER: str = "openai"  # openai, huggingface
    EMBEDDING_MODEL: str = "text-embedding-3-large"
    HF_EMBEDDING_MODEL: str = "BAAI/bge-large-en-v1.5"

    # Vector Store Settings
    VECTOR_STORE: str = "faiss"  # faiss, chroma
    VECTOR_STORE_PATH: str = "./data/vector_store"

    # RAG Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RETRIEVAL: int = 5

    # File Upload Settings
    UPLOAD_DIR: str = "./data/uploads"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [".py", ".js", ".ts", ".java", ".cpp", ".go", ".rs", ".rb"]

    # Cache Settings
    CACHE_DIR: str = "./data/cache"
    CACHE_TTL: int = 3600  # 1 hour

    # Analysis Settings
    MAX_FILE_SIZE: int = 1024 * 1024  # 1MB per file
    COMPLEXITY_THRESHOLD: int = 10
    ENABLE_SECURITY_SCAN: bool = True

    # GitHub Settings
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")

    # Database (for metadata)
    DATABASE_URL: str = "sqlite:///./data/autodev.db"

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60  # seconds

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Create necessary directories
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.CACHE_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.VECTOR_STORE_PATH).mkdir(parents=True, exist_ok=True)
