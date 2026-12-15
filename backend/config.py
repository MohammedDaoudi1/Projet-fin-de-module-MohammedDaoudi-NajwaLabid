import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration loaded from environment variables."""

    API_URL: str = os.getenv("API_URL", "http://127.0.0.1:8000")
    ML_MODEL_PATH: str = os.getenv("ML_MODEL_PATH", "models/fr_nfr_classifier.pkl")
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/custom_ai/weights/arch_transformer.pt")
    VOCAB_PATH: str = os.getenv("VOCAB_PATH", "models/custom_ai/vocabulary/vocab.json")
    MODEL_DEVICE: str = os.getenv("MODEL_DEVICE", "cpu")
    MODEL_MAX_LENGTH: int = int(os.getenv("MODEL_MAX_LENGTH", "192"))
    MODEL_CONFIDENCE_THRESHOLD: float = float(os.getenv("MODEL_CONFIDENCE_THRESHOLD", "0.50"))
    APP_API_KEY: str = os.getenv("APP_API_KEY", "")


settings = Settings()
