import joblib

# Charger le modèle
model = joblib.load("models/fr_nfr_classifier.pkl")

# Exemples de nouvelles exigences
requirements = [
    "The system shall allow users to create an account.",
    "The application must support 500 concurrent users.",
    "The administrator can delete user accounts.",
    "The system shall be available 99.9% of the time.",
    "Users can search for products.",
    "The application must encrypt sensitive information."
]

# Classification
predictions = model.predict(requirements)

probabilities = model.predict_proba(requirements)

# Affichage
for text, prediction, probability in zip(
    requirements,
    predictions,
    probabilities
):
    confidence = max(probability) * 100

    print("\nRequirement:", text)
    print("Classification:", prediction)
    print(f"Confidence: {confidence:.2f}%")