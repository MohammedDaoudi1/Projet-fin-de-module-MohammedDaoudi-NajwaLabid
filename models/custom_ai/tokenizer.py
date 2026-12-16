import json
import os
import re
import unicodedata
from collections import Counter


SPECIAL_TOKENS = {
    "<PAD>": 0,
    "<UNK>": 1,
    "<BOS>": 2,
    "<EOS>": 3,
    "<FR>": 4,
    "<NFR>": 5,
}


class ArchitectureTokenizer:
    """Custom word/symbol tokenizer trained from scratch on our software architecture corpus."""

    def __init__(self, max_length: int = 192, min_freq: int = 1):
        self.max_length = max_length
        self.min_freq = min_freq
        self.token_to_id: dict[str, int] = dict(SPECIAL_TOKENS)
        self.id_to_token: dict[int, str] = {v: k for k, v in SPECIAL_TOKENS.items()}

    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalize accents and whitespace while preserving technical tokens."""
        text = text.lower().strip()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(ch for ch in text if not unicodedata.combining(ch))
        return text

    @classmethod
    def tokenize(cls, text: str) -> list[str]:
        """Split text into clean word and numeric tokens, preserving special tags."""
        normalized = cls.normalize_text(text)
        # Keep special tags intact if passed
        tokens = re.findall(r"<(?:fr|nfr|bos|eos|pad|unk)>|[a-z0-9_]+|[%<>]", normalized)
        return tokens

    @staticmethod
    def format_requirements_input(fr: list[str], nfr: list[str]) -> str:
        """Format NFR and FR lists interleaved (NFR prioritized so architectural cues are never truncated)."""
        parts = []
        max_len = max(len(fr), len(nfr))
        for i in range(max_len):
            if i < len(nfr):
                parts.append(f"<NFR> {nfr[i]}")
            if i < len(fr):
                parts.append(f"<FR> {fr[i]}")
        return " ".join(parts)

    def fit(self, texts: list[str]) -> "ArchitectureTokenizer":
        """Build vocabulary from scratch from the training corpus."""
        counter: Counter[str] = Counter()
        for text in texts:
            for tok in self.tokenize(text):
                upper_tok = tok.upper()
                if upper_tok in SPECIAL_TOKENS:
                    continue
                counter[tok] += 1

        self.token_to_id = dict(SPECIAL_TOKENS)
        next_id = len(SPECIAL_TOKENS)
        for token, freq in sorted(counter.items(), key=lambda x: (-x[1], x[0])):
            if freq >= self.min_freq and token not in self.token_to_id:
                self.token_to_id[token] = next_id
                next_id += 1

        self.id_to_token = {idx: tok for tok, idx in self.token_to_id.items()}
        return self

    @property
    def vocab_size(self) -> int:
        return len(self.token_to_id)

    def encode(self, text: str, max_length: int | None = None) -> tuple[list[int], list[int]]:
        """Encode text into fixed-length token IDs and attention mask (1=real, 0=pad)."""
        limit = max_length or self.max_length
        raw_tokens = self.tokenize(text)
        ids = [SPECIAL_TOKENS["<BOS>"]]

        for tok in raw_tokens:
            upper_tok = tok.upper()
            if upper_tok in SPECIAL_TOKENS:
                ids.append(SPECIAL_TOKENS[upper_tok])
            else:
                ids.append(self.token_to_id.get(tok, SPECIAL_TOKENS["<UNK>"]))
            if len(ids) >= limit - 1:
                break

        ids.append(SPECIAL_TOKENS["<EOS>"])
        mask = [1] * len(ids)

        pad_len = limit - len(ids)
        if pad_len > 0:
            ids.extend([SPECIAL_TOKENS["<PAD>"]] * pad_len)
            mask.extend([0] * pad_len)

        return ids[:limit], mask[:limit]

    def decode(self, ids: list[int]) -> str:
        """Decode token IDs back to readable tokens."""
        tokens = []
        for idx in ids:
            tok = self.id_to_token.get(int(idx), "<UNK>")
            if tok in ("<PAD>", "<BOS>", "<EOS>"):
                continue
            tokens.append(tok)
        return " ".join(tokens)

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        payload = {
            "max_length": self.max_length,
            "min_freq": self.min_freq,
            "vocab_size": self.vocab_size,
            "token_to_id": self.token_to_id,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path: str) -> "ArchitectureTokenizer":
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        tok = cls(
            max_length=payload.get("max_length", 192),
            min_freq=payload.get("min_freq", 1),
        )
        tok.token_to_id = {k: int(v) for k, v in payload["token_to_id"].items()}
        tok.id_to_token = {v: k for k, v in tok.token_to_id.items()}
        return tok
