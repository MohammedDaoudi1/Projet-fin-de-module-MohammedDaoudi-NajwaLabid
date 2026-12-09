import json
import re
import ollama
from backend.config import settings

CRITERIA_KEYS = [
    ("cout", "Coût"),
    ("performance", "Performance"),
    ("scalabilite", "Scalabilité"),
    ("securite", "Sécurité"),
    ("maintenabilite", "Maintenabilité"),
    ("complexite_developpement", "Complexité de développement"),
    ("disponibilite", "Disponibilité"),
]

DEFAULT_ARCHITECTURES = ["Monolithique", "Microservices", "Serverless"]


def _extract_json_payload(raw_text: str) -> dict:
    """Parse JSON from LLM output, stripping markdown fences and repairing minor truncation if needed."""
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        candidate = match.group(0) if match else cleaned
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            # Attempt basic truncation repair by closing open quotes/brackets
            repaired = candidate.rstrip(", \n\r\t")
            if repaired.count('"') % 2 == 1:
                repaired += '"'
            open_brackets = repaired.count("[") - repaired.count("]")
            open_braces = repaired.count("{") - repaired.count("}")
            repaired += "]" * max(0, open_brackets)
            repaired += "}" * max(0, open_braces)
            return json.loads(repaired)


def _clamp_score(value) -> int:
    try:
        score = int(round(float(value)))
    except (TypeError, ValueError):
        score = 3
    return max(1, min(5, score))


def _normalize_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _normalize_analysis(data: dict) -> dict:
    """Ensure all required fields exist with consistent types and valid 1-5 scores."""
    raw_archs = data.get("architectures", [])
    arch_by_name = {}
    if isinstance(raw_archs, list):
        for item in raw_archs:
            if isinstance(item, dict) and item.get("name"):
                arch_by_name[str(item["name"]).strip().lower()] = item

    normalized_archs = []
    for default_name in DEFAULT_ARCHITECTURES:
        matched = None
        for key, val in arch_by_name.items():
            if default_name.lower() in key or key in default_name.lower():
                matched = val
                break
        item = matched or {}
        raw_scores = item.get("scores", {}) if isinstance(item.get("scores"), dict) else {}
        scores = {}
        for k, label in CRITERIA_KEYS:
            val = raw_scores.get(k, raw_scores.get(label, 3))
            scores[k] = _clamp_score(val)

        normalized_archs.append({
            "name": default_name,
            "description": str(item.get("description") or f"Architecture {default_name}.").strip(),
            "avantages": _normalize_list(item.get("avantages")) or ["Non précisé par le modèle."],
            "inconvenients": _normalize_list(item.get("inconvenients")) or ["Non précisé par le modèle."],
            "risques": _normalize_list(item.get("risques")) or ["Non précisé par le modèle."],
            "scores": scores,
            "justification": str(item.get("justification") or "Justification basée sur les exigences fournies.").strip(),
        })

    rec = data.get("recommended_architecture", {})
    if not isinstance(rec, dict):
        rec = {"name": str(rec)}

    rec_name = str(rec.get("name") or "").strip()
    valid_names = {name.lower(): name for name in DEFAULT_ARCHITECTURES}
    if "|" in rec_name or rec_name.lower() not in valid_names:
        # Pick the architecture with the highest sum of scores
        best_arch = max(
            normalized_archs,
            key=lambda a: sum(a.get("scores", {}).values()),
        )
        rec_name = best_arch["name"]
    else:
        rec_name = valid_names[rec_name.lower()]

    return {
        "project_summary": str(data.get("project_summary") or "Résumé basé sur les exigences analysées.").strip(),
        "architectures": normalized_archs,
        "recommended_architecture": {
            "name": rec_name,
            "justification": str(rec.get("justification") or "").strip(),
            "technologies": _normalize_list(rec.get("technologies")),
            "conditions_changement": str(rec.get("conditions_changement") or "").strip(),
        },
        "hypotheses": _normalize_list(data.get("hypotheses")),
        "informations_manquantes": _normalize_list(data.get("informations_manquantes")),
    }


def compare_architectures(fr: list[str], nfr: list[str]) -> dict:
    """Compare Monolithique, Microservices, and Serverless architectures using local Ollama LLM."""
    fr_sample = fr[:12]
    nfr_sample = nfr[:12]
    fr_block = "\n".join(f"- {item[:140]}" for item in fr_sample) if fr_sample else "- Aucune"
    nfr_block = "\n".join(f"- {item[:140]}" for item in nfr_sample) if nfr_sample else "- Aucune"

    prompt = f"""Tu es un architecte logiciel senior. Réponds STRICTEMENT en JSON valide et concis (en français).

EXIGENCES ({len(fr)} FR, {len(nfr)} NFR) :
FR :
{fr_block}

NFR :
{nfr_block}

RÈGLES :
- Compare "Monolithique", "Microservices", "Serverless" sans favoriser les microservices par défaut.
- Notes de 1 à 5 : cout, performance, scalabilite, securite, maintenabilite, complexite_developpement (5=simple), disponibilite.
- Sois très concis (1 phrase par champ, 2 points max par liste) pour répondre rapidement.
- Signale les hypothèses et informations manquantes sans rien inventer.

JSON ATTENDU :
{{
  "project_summary": "Résumé en 1-2 phrases",
  "architectures": [
    {{
      "name": "Monolithique",
      "description": "...",
      "avantages": ["...", "..."],
      "inconvenients": ["...", "..."],
      "risques": ["..."],
      "scores": {{"cout": 4, "performance": 4, "scalabilite": 2, "securite": 4, "maintenabilite": 3, "complexite_developpement": 5, "disponibilite": 3}},
      "justification": "..."
    }},
    {{
      "name": "Microservices",
      "description": "...",
      "avantages": ["...", "..."],
      "inconvenients": ["...", "..."],
      "risques": ["..."],
      "scores": {{"cout": 2, "performance": 3, "scalabilite": 5, "securite": 3, "maintenabilite": 4, "complexite_developpement": 2, "disponibilite": 5}},
      "justification": "..."
    }},
    {{
      "name": "Serverless",
      "description": "...",
      "avantages": ["...", "..."],
      "inconvenients": ["...", "..."],
      "risques": ["..."],
      "scores": {{"cout": 4, "performance": 3, "scalabilite": 5, "securite": 3, "maintenabilite": 3, "complexite_developpement": 3, "disponibilite": 4}},
      "justification": "..."
    }}
  ],
  "recommended_architecture": {{
    "name": "Monolithique",
    "justification": "Choisis UNE seule architecture (Monolithique, Microservices ou Serverless) et justifie selon les FR/NFR.",
    "technologies": ["...", "..."],
    "conditions_changement": "..."
  }},
  "hypotheses": ["..."],
  "informations_manquantes": ["..."]
}}"""

    response = ollama.chat(
        model=settings.OLLAMA_MODEL,
        format="json",
        options={"temperature": 0.1, "num_predict": 1100, "num_ctx": 2048},
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    raw_content = response["message"]["content"]
    parsed = _extract_json_payload(raw_content)
    return _normalize_analysis(parsed)
