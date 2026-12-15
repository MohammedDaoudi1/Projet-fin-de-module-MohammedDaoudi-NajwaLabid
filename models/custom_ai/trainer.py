import json
import os
import random
import time
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from models.custom_ai.config import CustomAIConfig, ai_config
from models.custom_ai.dataset import ArchitectureDataset
from models.custom_ai.model import build_model, count_parameters, save_checkpoint
from models.custom_ai.tokenizer import ArchitectureTokenizer


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def compute_multitask_loss(
    outputs: dict[str, torch.Tensor],
    batch: dict[str, torch.Tensor],
    ce_loss_fn: nn.Module,
    mse_loss_fn: nn.Module,
    bce_loss_fn: nn.Module,
) -> tuple[torch.Tensor, dict[str, float]]:
    loss_arch = ce_loss_fn(outputs["arch_logits"], batch["arch_label"])
    loss_scores = mse_loss_fn(outputs["score_preds"], batch["score_target"])
    loss_comp = bce_loss_fn(outputs["component_logits"], batch["component_target"])
    loss_risk = bce_loss_fn(outputs["risk_logits"], batch["risk_target"])

    total = loss_arch + 0.5 * loss_scores + 0.6 * loss_comp + 0.4 * loss_risk
    breakdown = {
        "arch": float(loss_arch.item()),
        "scores": float(loss_scores.item()),
        "components": float(loss_comp.item()),
        "risks": float(loss_risk.item()),
    }
    return total, breakdown


def _f1_binary(preds: torch.Tensor, targets: torch.Tensor) -> float:
    tp = torch.sum((preds == 1) & (targets == 1)).item()
    fp = torch.sum((preds == 1) & (targets == 0)).item()
    fn = torch.sum((preds == 0) & (targets == 1)).item()
    denom = 2 * tp + fp + fn
    return (2 * tp / denom) if denom > 0 else 0.0


def run_training(
    train_path: str = "datasets/train.json",
    val_path: str = "datasets/validation.json",
    cfg: CustomAIConfig = ai_config,
) -> dict:
    """Train ArchTransformerNet from scratch with random initialization and save best weights."""
    set_seed(cfg.random_seed)
    start_time = time.time()

    with open(train_path, "r", encoding="utf-8") as f:
        train_raw = json.load(f)

    # 1. Fit custom tokenizer strictly on training corpus
    corpus_texts = [
        ArchitectureTokenizer.format_requirements_input(item["fr"], item["nfr"])
        for item in train_raw
    ]
    tokenizer = ArchitectureTokenizer(max_length=cfg.max_length, min_freq=cfg.min_token_freq)
    tokenizer.fit(corpus_texts)
    tokenizer.save(cfg.vocab_path)

    # 2. Datasets & DataLoaders
    train_ds = ArchitectureDataset(train_path, tokenizer)
    val_ds = ArchitectureDataset(val_path, tokenizer)
    train_loader = DataLoader(train_ds, batch_size=cfg.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=cfg.batch_size, shuffle=False)

    # 3. Fresh model with random weights
    model = build_model(tokenizer.vocab_size, cfg).to(cfg.device)
    total_params, trainable_params = count_parameters(model)

    ce_loss_fn = nn.CrossEntropyLoss()
    mse_loss_fn = nn.MSELoss()
    bce_loss_fn = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=cfg.learning_rate,
        weight_decay=cfg.weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=cfg.epochs)

    best_val_loss = float("inf")
    best_epoch = 0
    history: list[dict] = []

    for epoch in range(1, cfg.epochs + 1):
        model.train()
        train_loss_sum = 0.0
        train_correct = 0
        train_total = 0

        for batch in train_loader:
            input_ids = batch["input_ids"].to(cfg.device)
            attention_mask = batch["attention_mask"].to(cfg.device)
            batch_dev = {k: v.to(cfg.device) for k, v in batch.items()}

            optimizer.zero_grad()
            outputs = model(input_ids, attention_mask)
            loss, _ = compute_multitask_loss(outputs, batch_dev, ce_loss_fn, mse_loss_fn, bce_loss_fn)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()

            bs = input_ids.size(0)
            train_loss_sum += loss.item() * bs
            preds = torch.argmax(outputs["arch_logits"], dim=-1)
            train_correct += (preds == batch_dev["arch_label"]).sum().item()
            train_total += bs

        scheduler.step()

        # Validation
        model.eval()
        val_loss_sum = 0.0
        val_correct = 0
        val_total = 0
        val_mae_sum = 0.0
        all_comp_preds, all_comp_targets = [], []

        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(cfg.device)
                attention_mask = batch["attention_mask"].to(cfg.device)
                batch_dev = {k: v.to(cfg.device) for k, v in batch.items()}

                outputs = model(input_ids, attention_mask)
                loss, _ = compute_multitask_loss(outputs, batch_dev, ce_loss_fn, mse_loss_fn, bce_loss_fn)

                bs = input_ids.size(0)
                val_loss_sum += loss.item() * bs
                preds = torch.argmax(outputs["arch_logits"], dim=-1)
                val_correct += (preds == batch_dev["arch_label"]).sum().item()
                val_total += bs

                val_mae_sum += torch.abs(outputs["score_preds"] - batch_dev["score_target"]).mean().item() * bs
                comp_pred = (torch.sigmoid(outputs["component_logits"]) >= cfg.confidence_threshold).int()
                all_comp_preds.append(comp_pred.cpu())
                all_comp_targets.append(batch_dev["component_target"].int().cpu())

        train_loss = train_loss_sum / max(1, train_total)
        val_loss = val_loss_sum / max(1, val_total)
        train_acc = train_correct / max(1, train_total)
        val_acc = val_correct / max(1, val_total)
        val_score_mae = val_mae_sum / max(1, val_total)
        val_comp_f1 = _f1_binary(torch.cat(all_comp_preds), torch.cat(all_comp_targets))

        epoch_record = {
            "epoch": epoch,
            "train_loss": round(train_loss, 4),
            "val_loss": round(val_loss, 4),
            "train_accuracy": round(train_acc, 4),
            "val_accuracy": round(val_acc, 4),
            "val_score_mae": round(val_score_mae, 4),
            "val_component_f1": round(val_comp_f1, 4),
        }
        history.append(epoch_record)

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch
            save_checkpoint(model, tokenizer.vocab_size, cfg, cfg.model_path)

    duration = round(time.time() - start_time, 2)
    summary = {
        "model_name": cfg.model_name,
        "vocab_size": tokenizer.vocab_size,
        "total_parameters": total_params,
        "trainable_parameters": trainable_params,
        "epochs": cfg.epochs,
        "best_epoch": best_epoch,
        "best_val_loss": round(best_val_loss, 4),
        "training_time_seconds": duration,
        "hyperparameters": {
            "d_model": cfg.d_model,
            "nhead": cfg.nhead,
            "num_layers": cfg.num_layers,
            "dim_feedforward": cfg.dim_feedforward,
            "dropout": cfg.dropout,
            "max_length": cfg.max_length,
            "batch_size": cfg.batch_size,
            "learning_rate": cfg.learning_rate,
            "weight_decay": cfg.weight_decay,
        },
        "history": history,
    }

    os.makedirs(os.path.dirname(cfg.history_path), exist_ok=True)
    with open(cfg.history_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    return summary
