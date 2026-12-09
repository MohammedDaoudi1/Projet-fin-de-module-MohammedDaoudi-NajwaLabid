import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Chargement de la dataset
print("Chargement de la dataset...")

df = pd.read_excel("dataset/FR_NFR_Dataset.xlsx")

print("Dimensions initiales :", df.shape)

# 2. Nettoyage des données
df = df.dropna(subset=["Requirement Text", "Type"])

df["Requirement Text"] = (
    df["Requirement Text"].astype(str).str.strip()
)

df["Type"] = df["Type"].astype(str).str.strip()

# Suppression des textes vides
df = df[df["Requirement Text"] != ""]

print("\nDistribution des classes :")
print(df["Type"].value_counts())

# 3. Séparation des données
X = df["Requirement Text"]
y = df["Type"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTaille entraînement :", len(X_train))
print("Taille test :", len(X_test))

# 4. Création du pipeline ML
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    )
])

# 5. Entraînement
print("\nEntraînement du modèle...")

model.fit(X_train, y_train)

# 6. Prédictions
y_pred = model.predict(X_test)

# 7. Évaluation
accuracy = accuracy_score(y_test, y_pred)

print("\n========== RÉSULTATS ==========")

print(f"Accuracy : {accuracy:.4f}")

print("\nClassification Report :")
print(classification_report(y_test, y_pred))

print("\nMatrice de confusion :")
print(confusion_matrix(y_test, y_pred))

# 8. Sauvegarde du modèle
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/fr_nfr_classifier.pkl")

print("\nModèle sauvegardé avec succès !")