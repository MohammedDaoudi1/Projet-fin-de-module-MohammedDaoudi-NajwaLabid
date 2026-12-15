import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

ARCHITECTURES = ["Monolithique", "Microservices", "Serverless"]

CRITERIA_KEYS = [
    "cout",
    "performance",
    "scalabilite",
    "securite",
    "maintenabilite",
    "complexite_developpement",
    "disponibilite",
]

CRITERIA_LABELS = {
    "cout": "Coût",
    "performance": "Performance",
    "scalabilite": "Scalabilité",
    "securite": "Sécurité",
    "maintenabilite": "Maintenabilité",
    "complexite_developpement": "Complexité de développement",
    "disponibilite": "Disponibilité",
}

COMPONENT_TAGS = [
    "auth",
    "catalog_search",
    "orders_transactions",
    "payments",
    "analytics_reporting",
    "notifications",
    "realtime_events",
    "media_storage",
    "admin_panel",
    "api_gateway",
    "cache_redis",
    "async_queue",
    "audit_security",
]

RISK_TAGS = [
    "high_concurrency",
    "strict_security",
    "low_budget",
    "rapid_mvp",
    "distributed_complexity",
    "cold_start_risk",
    "missing_sla",
    "missing_budget",
    "missing_team_size",
]


@dataclass
class CustomAIConfig:
    """Hyperparameters and paths for the from-scratch PyTorch model."""

    model_name: str = "ArchTransformerNet-v1"
    model_path: str = os.getenv("MODEL_PATH", "models/custom_ai/weights/arch_transformer.pt")
    vocab_path: str = os.getenv("VOCAB_PATH", "models/custom_ai/vocabulary/vocab.json")
    history_path: str = "models/custom_ai/weights/training_history.json"
    eval_report_path: str = "models/custom_ai/weights/evaluation_report.json"
    device: str = os.getenv("MODEL_DEVICE", "cpu")
    max_length: int = int(os.getenv("MODEL_MAX_LENGTH", "192"))
    confidence_threshold: float = float(os.getenv("MODEL_CONFIDENCE_THRESHOLD", "0.50"))

    # Neural network hyperparameters
    d_model: int = 128
    nhead: int = 4
    num_layers: int = 3
    dim_feedforward: int = 256
    dropout: float = 0.15

    # Training hyperparameters
    batch_size: int = 16
    epochs: int = 35
    learning_rate: float = 1.5e-3
    weight_decay: float = 1e-4
    min_token_freq: int = 1
    random_seed: int = 42

    architectures: list[str] = field(default_factory=lambda: list(ARCHITECTURES))
    criteria_keys: list[str] = field(default_factory=lambda: list(CRITERIA_KEYS))
    component_tags: list[str] = field(default_factory=lambda: list(COMPONENT_TAGS))
    risk_tags: list[str] = field(default_factory=lambda: list(RISK_TAGS))


ai_config = CustomAIConfig()
