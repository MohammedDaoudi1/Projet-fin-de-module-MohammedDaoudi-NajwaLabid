import json
import torch
from torch.utils.data import Dataset
from models.custom_ai.config import ARCHITECTURES, COMPONENT_TAGS, CRITERIA_KEYS, RISK_TAGS
from models.custom_ai.tokenizer import ArchitectureTokenizer


class ArchitectureDataset(Dataset):
    """PyTorch Dataset encoding FR/NFR specifications and multi-task architecture targets."""

    def __init__(self, json_path: str, tokenizer: ArchitectureTokenizer):
        with open(json_path, "r", encoding="utf-8") as f:
            self.samples = json.load(f)
        self.tokenizer = tokenizer
        self.arch_to_idx = {name: i for i, name in enumerate(ARCHITECTURES)}

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> dict[str, torch.Tensor]:
        sample = self.samples[idx]
        text = self.tokenizer.format_requirements_input(sample["fr"], sample["nfr"])
        input_ids, attention_mask = self.tokenizer.encode(text)

        arch_label = self.arch_to_idx[sample["recommended_architecture"]]

        # Score matrix: shape (3, 7)
        score_matrix = []
        for arch in ARCHITECTURES:
            arch_scores = sample["scores"][arch]
            score_matrix.append([float(arch_scores[k]) for k in CRITERIA_KEYS])

        comp_set = set(sample.get("components", []))
        comp_target = [1.0 if tag in comp_set else 0.0 for tag in COMPONENT_TAGS]

        risk_set = set(sample.get("risks", []))
        risk_target = [1.0 if tag in risk_set else 0.0 for tag in RISK_TAGS]

        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "arch_label": torch.tensor(arch_label, dtype=torch.long),
            "score_target": torch.tensor(score_matrix, dtype=torch.float32),
            "component_target": torch.tensor(comp_target, dtype=torch.float32),
            "risk_target": torch.tensor(risk_target, dtype=torch.float32),
        }
