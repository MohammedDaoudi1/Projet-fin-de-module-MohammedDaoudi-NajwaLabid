from models.custom_ai.config import CRITERIA_KEYS as _KEYS, CRITERIA_LABELS as _LABELS
from models.custom_ai.inference import get_architecture_engine

CRITERIA_KEYS = [(k, _LABELS[k]) for k in _KEYS]


def compare_architectures(fr: list[str], nfr: list[str]) -> dict:
    """Compare Monolithique, Microservices, and Serverless using our from-scratch PyTorch model."""
    engine = get_architecture_engine()
    return engine.predict_architecture(fr, nfr)
