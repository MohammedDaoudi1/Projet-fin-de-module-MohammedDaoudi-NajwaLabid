import joblib
from backend.config import settings

model = joblib.load(settings.ML_MODEL_PATH)


def classify_requirement(text: str) -> dict:
    """Classify a single requirement into FR or NFR with confidence score."""
    prediction = model.predict([text])[0]
    probabilities = model.predict_proba([text])[0]
    confidence = max(probabilities) * 100

    return {
        "requirement": text,
        "classification": str(prediction),
        "confidence": round(float(confidence), 2),
    }


def compute_statistics(items: list[dict]) -> dict:
    """Compute FR/NFR counts and percentages from classified requirements."""
    total = len(items)
    fr_count = sum(1 for item in items if item.get("classification") == "FR")
    nfr_count = sum(1 for item in items if item.get("classification") == "NFR")

    fr_percentage = round((fr_count / total) * 100, 2) if total > 0 else 0.0
    nfr_percentage = round((nfr_count / total) * 100, 2) if total > 0 else 0.0

    return {
        "total": total,
        "fr_count": fr_count,
        "nfr_count": nfr_count,
        "fr_percentage": fr_percentage,
        "nfr_percentage": nfr_percentage,
    }


def classify_requirements_batch(texts: list[str]) -> dict:
    """Classify a batch of requirements and return results with FR/NFR statistics."""
    cleaned_texts = [t.strip() for t in texts if t and t.strip()]
    if not cleaned_texts:
        return {
            "requirements": [],
            "statistics": compute_statistics([]),
        }

    predictions = model.predict(cleaned_texts)
    probabilities = model.predict_proba(cleaned_texts)

    results = []
    for idx, (text, prediction, probability) in enumerate(zip(cleaned_texts, predictions, probabilities), start=1):
        confidence = max(probability) * 100
        results.append({
            "id": idx,
            "requirement": text,
            "classification": str(prediction),
            "confidence": round(float(confidence), 2),
        })

    return {
        "requirements": results,
        "statistics": compute_statistics(results),
    }
