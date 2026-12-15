import json
import os
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from torch.utils.data import DataLoader

from models.custom_ai.config import ARCHITECTURES, CustomAIConfig, ai_config
from models.custom_ai.dataset import ArchitectureDataset
from models.custom_ai.model import load_checkpoint
from models.custom_ai.tokenizer import ArchitectureTokenizer


def evaluate_on_test(
    test_path: str = "datasets/test.json",
    cfg: CustomAIConfig = ai_config,
) -> dict:
    """Evaluate trained ArchTransformerNet on the held-out test set."""
    tokenizer = ArchitectureTokenizer.load(cfg.vocab_path)
    model, checkpoint = load_checkpoint(cfg, cfg.model_path)

    test_ds = ArchitectureDataset(test_path, tokenizer)
    test_loader = DataLoader(test_ds, batch_size=cfg.batch_size, shuffle=False)

    y_true, y_pred = [], []
    score_preds_all, score_targets_all = [], []
    comp_preds_all, comp_targets_all = [], []
    risk_preds_all, risk_targets_all = [], []

    model.eval()
    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch["input_ids"].to(cfg.device)
            attention_mask = batch["attention_mask"].to(cfg.device)
            outputs = model(input_ids, attention_mask)

            arch_pred = torch.argmax(outputs["arch_logits"], dim=-1).cpu().tolist()
            y_pred.extend(arch_pred)
            y_true.extend(batch["arch_label"].tolist())

            score_preds_all.append(outputs["score_preds"].cpu())
            score_targets_all.append(batch["score_target"])

            comp_pred = (torch.sigmoid(outputs["component_logits"]) >= cfg.confidence_threshold).int().cpu()
            comp_preds_all.append(comp_pred)
            comp_targets_all.append(batch["component_target"].int())

            risk_pred = (torch.sigmoid(outputs["risk_logits"]) >= cfg.confidence_threshold).int().cpu()
            risk_preds_all.append(risk_pred)
            risk_targets_all.append(batch["risk_target"].int())

    score_preds_t = torch.cat(score_preds_all)
    score_targets_t = torch.cat(score_targets_all)
    score_mae = float(torch.abs(score_preds_t - score_targets_t).mean().item())
    score_rmse = float(torch.sqrt(torch.mean((score_preds_t - score_targets_t) ** 2)).item())

    comp_f1 = float(
        f1_score(
            torch.cat(comp_targets_all).numpy(),
            torch.cat(comp_preds_all).numpy(),
            average="micro",
            zero_division=0,
        )
    )
    risk_f1 = float(
        f1_score(
            torch.cat(risk_targets_all).numpy(),
            torch.cat(risk_preds_all).numpy(),
            average="micro",
            zero_division=0,
        )
    )

    acc = float(accuracy_score(y_true, y_pred))
    cm = confusion_matrix(y_true, y_pred).tolist()
    cls_report = classification_report(
        y_true,
        y_pred,
        target_names=ARCHITECTURES,
        output_dict=True,
        zero_division=0,
    )

    report = {
        "model_name": checkpoint.get("model_name", cfg.model_name),
        "test_samples": len(test_ds),
        "architecture_accuracy": round(acc, 4),
        "score_mae": round(score_mae, 4),
        "score_rmse": round(score_rmse, 4),
        "component_micro_f1": round(comp_f1, 4),
        "risk_micro_f1": round(risk_f1, 4),
        "confusion_matrix": cm,
        "classification_report": cls_report,
    }

    os.makedirs(os.path.dirname(cfg.eval_report_path), exist_ok=True)
    with open(cfg.eval_report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    return report
