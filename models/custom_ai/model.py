import os
import torch
from models.custom_ai.architecture import ArchTransformerNet
from models.custom_ai.config import CustomAIConfig


def count_parameters(model: torch.nn.Module) -> tuple[int, int]:
    """Return (total_params, trainable_params)."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


def build_model(vocab_size: int, cfg: CustomAIConfig) -> ArchTransformerNet:
    """Instantiate a fresh randomly-initialized ArchTransformerNet."""
    return ArchTransformerNet(
        vocab_size=vocab_size,
        d_model=cfg.d_model,
        nhead=cfg.nhead,
        num_layers=cfg.num_layers,
        dim_feedforward=cfg.dim_feedforward,
        dropout=cfg.dropout,
        max_length=cfg.max_length,
        num_architectures=len(cfg.architectures),
        num_criteria=len(cfg.criteria_keys),
        num_components=len(cfg.component_tags),
        num_risks=len(cfg.risk_tags),
    )


def save_checkpoint(model: ArchTransformerNet, vocab_size: int, cfg: CustomAIConfig, path: str | None = None) -> str:
    """Save model state_dict and architecture hyperparameters."""
    target = path or cfg.model_path
    os.makedirs(os.path.dirname(target), exist_ok=True)
    total_params, trainable_params = count_parameters(model)
    checkpoint = {
        "model_name": cfg.model_name,
        "vocab_size": vocab_size,
        "hyperparameters": {
            "d_model": cfg.d_model,
            "nhead": cfg.nhead,
            "num_layers": cfg.num_layers,
            "dim_feedforward": cfg.dim_feedforward,
            "dropout": cfg.dropout,
            "max_length": cfg.max_length,
        },
        "total_parameters": total_params,
        "trainable_parameters": trainable_params,
        "state_dict": model.state_dict(),
    }
    torch.save(checkpoint, target)
    return target


def load_checkpoint(cfg: CustomAIConfig, path: str | None = None) -> tuple[ArchTransformerNet, dict]:
    """Load model weights from disk without retraining."""
    target = path or cfg.model_path
    checkpoint = torch.load(target, map_location=cfg.device, weights_only=True)
    hp = checkpoint["hyperparameters"]
    model = ArchTransformerNet(
        vocab_size=checkpoint["vocab_size"],
        d_model=hp["d_model"],
        nhead=hp["nhead"],
        num_layers=hp["num_layers"],
        dim_feedforward=hp["dim_feedforward"],
        dropout=hp["dropout"],
        max_length=hp["max_length"],
        num_architectures=len(cfg.architectures),
        num_criteria=len(cfg.criteria_keys),
        num_components=len(cfg.component_tags),
        num_risks=len(cfg.risk_tags),
    )
    model.load_state_dict(checkpoint["state_dict"])
    model.to(cfg.device)
    model.eval()
    return model, checkpoint
