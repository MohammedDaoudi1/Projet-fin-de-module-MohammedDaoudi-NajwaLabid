from pathlib import Path
import joblib


ROOT_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT_DIR / "models" / "fr_nfr_classifier.joblib"


class ClassifierService:
    """Service de classification des exigences FR et NFR."""

    def __init__(self, model_path=MODEL_PATH):
        self.model_path = Path(model_path)
        self.model = None
        self.load_model()

    def load_model(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Modèle introuvable : {self.model_path}"
            )

        self.model = joblib.load(self.model_path)

    def predict(self, requirement_text: str) -> dict:
        if not isinstance(requirement_text, str):
            raise TypeError("L'exigence doit être une chaîne de caractères.")

        requirement_text = requirement_text.strip()

        if not requirement_text:
            raise ValueError("Le texte de l'exigence est vide.")

        prediction = self.model.predict([requirement_text])[0]
        probabilities = self.model.predict_proba([requirement_text])[0]

        class_probabilities = {
            str(label): round(float(probability), 4)
            for label, probability in zip(
                self.model.classes_,
                probabilities
            )
        }

        confidence = class_probabilities[str(prediction)]

        return {
            "requirement": requirement_text,
            "classification": str(prediction),
            "confidence": confidence,
            "probabilities": class_probabilities,
            "description": (
                "Exigence fonctionnelle"
                if prediction == "FR"
                else "Exigence non fonctionnelle"
            )
        }


# Instance réutilisable par les autres services
classifier_service = ClassifierService()


def classify_requirement(requirement_text: str) -> dict:
    return classifier_service.predict(requirement_text)
