import math
import torch
import torch.nn as nn


class PositionalEncoding(nn.Module):
    """Sinusoidal positional encoding implemented from scratch."""

    def __init__(self, d_model: int, max_len: int = 512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, : x.size(1), :]


class AttentionPooling(nn.Module):
    """Learnable masked attention pooling over sequence token representations."""

    def __init__(self, d_model: int):
        super().__init__()
        self.attn_proj = nn.Linear(d_model, 1)

    def forward(self, x: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        # x: (B, L, D), attention_mask: (B, L) with 1 for real tokens, 0 for pad
        scores = self.attn_proj(x).squeeze(-1)  # (B, L)
        scores = scores.masked_fill(attention_mask == 0, -1e9)
        weights = torch.softmax(scores, dim=-1).unsqueeze(-1)  # (B, L, 1)
        return torch.sum(x * weights, dim=1)  # (B, D)


class ArchTransformerNet(nn.Module):
    """
    Custom Multi-Task Transformer Encoder trained from scratch for Software Architecture Analysis.

    Outputs:
      - arch_logits: (B, 3) logits for [Monolithique, Microservices, Serverless]
      - score_preds: (B, 3, 7) predicted criteria scores in [1.0, 5.0]
      - component_logits: (B, num_components) multi-label logits for architectural modules
      - risk_logits: (B, num_risks) multi-label logits for risk & missing-info flags
    """

    def __init__(
        self,
        vocab_size: int,
        d_model: int = 128,
        nhead: int = 4,
        num_layers: int = 3,
        dim_feedforward: int = 256,
        dropout: float = 0.15,
        max_length: int = 192,
        num_architectures: int = 3,
        num_criteria: int = 7,
        num_components: int = 13,
        num_risks: int = 9,
    ):
        super().__init__()
        self.num_architectures = num_architectures
        self.num_criteria = num_criteria

        self.token_embedding = nn.Embedding(vocab_size, d_model, padding_idx=0)
        self.pos_encoder = PositionalEncoding(d_model, max_len=max_length + 16)
        self.embed_dropout = nn.Dropout(dropout)

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.layer_norm = nn.LayerNorm(d_model)
        self.pooling = AttentionPooling(d_model)

        self.shared_proj = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.GELU(),
            nn.Dropout(dropout),
        )

        # Head 1: Recommended Architecture classification (3 classes)
        self.arch_head = nn.Linear(d_model, num_architectures)

        # Head 2: 3x7 Criteria Scores regression in [1, 5]
        self.score_head = nn.Linear(d_model, num_architectures * num_criteria)

        # Head 3: Architectural Components multi-label classification
        self.component_head = nn.Linear(d_model, num_components)

        # Head 4: Risk & Missing-info multi-label classification
        self.risk_head = nn.Linear(d_model, num_risks)

        self._init_weights_from_scratch()

    def _init_weights_from_scratch(self) -> None:
        """Explicitly initialize all weights randomly (no pretrained weights)."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, mean=0.0, std=0.02)
                if module.padding_idx is not None:
                    module.weight.data[module.padding_idx].zero_()

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> dict[str, torch.Tensor]:
        # PyTorch TransformerEncoder expects src_key_padding_mask=True for PAD positions
        key_padding_mask = attention_mask == 0

        x = self.token_embedding(input_ids)
        x = self.pos_encoder(x)
        x = self.embed_dropout(x)

        encoded = self.transformer_encoder(x, src_key_padding_mask=key_padding_mask)
        encoded = self.layer_norm(encoded)

        pooled = self.pooling(encoded, attention_mask)
        features = self.shared_proj(pooled)

        arch_logits = self.arch_head(features)
        raw_scores = self.score_head(features)
        # Map sigmoid output (0..1) to score range [1.0, 5.0]
        score_preds = 1.0 + 4.0 * torch.sigmoid(raw_scores).view(
            -1, self.num_architectures, self.num_criteria
        )
        component_logits = self.component_head(features)
        risk_logits = self.risk_head(features)

        return {
            "arch_logits": arch_logits,
            "score_preds": score_preds,
            "component_logits": component_logits,
            "risk_logits": risk_logits,
        }
