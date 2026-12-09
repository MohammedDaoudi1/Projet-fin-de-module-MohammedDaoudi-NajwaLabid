import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration loaded from environment variables."""

    API_URL: str = os.getenv("API_URL", "http://127.0.0.1:8000")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/fr_nfr_classifier.pkl")
    APP_API_KEY: str = os.getenv("APP_API_KEY", "")


settings = Settings()
