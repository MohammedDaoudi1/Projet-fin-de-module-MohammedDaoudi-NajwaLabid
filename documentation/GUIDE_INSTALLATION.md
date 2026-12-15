# Guide d'Installation et de Configuration (Windows)

Ce guide explique comment installer, configurer et entraîner les modèles du projet **Agent Architecte Logiciel – Conception Avancée** sur Windows.

---

## 1. Prérequis

- **Système d'exploitation** : Windows 10 / 11
- **Python** : version `3.13` (testé avec `3.13.2`)
- **Espace disque** : ~1,5 Go (incluant PyTorch CPU et l'environnement virtuel)
- **Aucune dépendance externe** : aucun compte OpenAI/Gemini/Claude ni installation d'Ollama n'est requis.

---

## 2. Création de l'environnement virtuel

Depuis la racine du projet `Agent_Architecte` :

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> Si PowerShell bloque l'exécution du script `Activate.ps1`, exécutez une fois :  
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

---

## 3. Installation des dépendances

```powershell
pip install -r requirements.txt
```

Les bibliothèques installées incluent notamment : `fastapi`, `uvicorn`, `streamlit`, `torch` (CPU), `scikit-learn`, `pandas`, `pypdf`, `python-docx`, `fpdf2`, `pytest`.

---

## 4. Configuration du fichier `.env`

Vérifiez la présence du fichier `.env` à la racine avec les paramètres suivants :

```env
API_URL=http://127.0.0.1:8000
ML_MODEL_PATH=models/fr_nfr_classifier.pkl
MODEL_PATH=models/custom_ai/weights/arch_transformer.pt
VOCAB_PATH=models/custom_ai/vocabulary/vocab.json
MODEL_DEVICE=cpu
MODEL_MAX_LENGTH=192
MODEL_CONFIDENCE_THRESHOLD=0.50
```

*(Optionnel)* Vous pouvez ajouter `APP_API_KEY=votre_cle_locale` si vous souhaitez activer la protection par header `X-API-Key` sur FastAPI.

---

## 5. Préparation des données et entraînement des modèles

Les poids pré-entraînés du projet sont déjà fournis (`models/fr_nfr_classifier.pkl` et `models/custom_ai/weights/arch_transformer.pt`). Pour reproduire l'entraînement depuis zéro :

### A. Classificateur ML FR/NFR (`TF-IDF + Logistic Regression`)
```powershell
.\venv\Scripts\python.exe train_model.py
```

### B. Modèle IA PyTorch *from scratch* (`ArchTransformerNet-v1`)
```powershell
.\venv\Scripts\python.exe -m training.train
```
Ce script exécute successivement :
1. `training.prepare_dataset` : génération de 600 cahiers des charges (dont 300 ancrés dans `dataset/FR_NFR_Dataset.xlsx`) et découpage stratifié `420 train / 90 validation / 90 test`.
2. `models.custom_ai.trainer` : construction du tokenizer (`2 999` tokens) et entraînement sur 35 époques.
3. `models.custom_ai.evaluator` : évaluation sur `datasets/test.json` et sauvegarde dans `models/custom_ai/weights/evaluation_report.json`.

---

## 6. Vérification de l'installation

Exécutez la suite de tests automatisés :

```powershell
.\venv\Scripts\pytest.exe -v tests/test_api.py
```

Résultat attendu : **11 passed**.
