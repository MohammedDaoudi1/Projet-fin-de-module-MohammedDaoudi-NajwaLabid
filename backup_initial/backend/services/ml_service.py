import joblib

MODEL_PATH = "models/fr_nfr_classifier.pkl"

model = joblib.load(MODEL_PATH)


def classify_requirement(text):

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba([text])[0]

    confidence = max(probabilities) * 100

    return {
        "requirement": text,
        "classification": prediction,
        "confidence": round(float(confidence), 2)
    }