from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# --------------------------------------------------
# 1. Chemins du projet
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = ROOT_DIR / "data" / "datasets" / "FR_NFR_Dataset.xlsx"
MODEL_DIR = ROOT_DIR / "models"
OUTPUT_DIR = ROOT_DIR / "outputs" / "comparisons"

MODEL_PATH = MODEL_DIR / "fr_nfr_classifier.joblib"
METRICS_PATH = OUTPUT_DIR / "fr_nfr_metrics.json"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Chargement et préparation des données
# --------------------------------------------------

def load_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATASET_PATH}"
        )

    df = pd.read_excel(DATASET_PATH)

    required_columns = ["Requirement Text", "Type"]

    if not all(column in df.columns for column in required_columns):
        raise ValueError(
            f"Colonnes attendues : {required_columns}. "
            f"Colonnes trouvées : {df.columns.tolist()}"
        )

    df = df[required_columns].copy()

    df["Requirement Text"] = (
        df["Requirement Text"].fillna("").astype(str).str.strip()
    )

    df["Type"] = (
        df["Type"].fillna("").astype(str).str.strip().str.upper()
    )

    # Supprimer les lignes sans texte ou sans étiquette
    df = df[
        (df["Requirement Text"] != "")
        & (df["Type"].isin(["FR", "NFR"]))
    ].copy()

    if df.empty:
        raise ValueError("Aucune donnée FR/NFR exploitable.")

    return df


# --------------------------------------------------
# 3. Entraînement du modèle
# --------------------------------------------------

def train():
    print("\n========== AGENT ARCHITECTE LOGICIEL ==========")
    print("Entraînement du classificateur FR/NFR\n")

    df = load_dataset()

    X = df["Requirement Text"]
    y = df["Type"]

    print(f"Nombre d'exigences exploitables : {len(df)}")
    print("\nRépartition des classes :")
    print(y.value_counts().to_string())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print(f"\nDonnées d'entraînement : {len(X_train)}")
    print(f"Données de test : {len(X_test)}")

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                strip_accents="unicode",
                ngram_range=(1, 2),
                min_df=2,
                max_features=50000,
                sublinear_tf=True,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ])

    print("\nEntraînement en cours...")
    model.fit(X_train, y_train)

    # --------------------------------------------------
    # 4. Évaluation
    # --------------------------------------------------

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    report = classification_report(
        y_test,
        predictions,
        labels=["FR", "NFR"],
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["FR", "NFR"],
    )

    print("\n========== RÉSULTATS ==========")
    print(f"Accuracy : {accuracy:.4f}")
    print("\nRapport de classification :")
    print(
        classification_report(
            y_test,
            predictions,
            labels=["FR", "NFR"],
            zero_division=0,
        )
    )

    print("Matrice de confusion :")
    print(matrix)

    # --------------------------------------------------
    # 5. Sauvegarde
    # --------------------------------------------------

    joblib.dump(model, MODEL_PATH)

    metrics = {
        "dataset": DATASET_PATH.name,
        "total_samples": len(df),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "accuracy": float(accuracy),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "classes": ["FR", "NFR"],
        "random_state": 42,
        "test_size": 0.20,
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4, ensure_ascii=False)

    print("\n========== SAUVEGARDE ==========")
    print(f"Modèle : {MODEL_PATH}")
    print(f"Métriques : {METRICS_PATH}")
    print("\nEntraînement terminé avec succès !")


if __name__ == "__main__":
    train()
