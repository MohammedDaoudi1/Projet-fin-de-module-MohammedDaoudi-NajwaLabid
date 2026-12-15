# Agent Architecte Logiciel – Conception Avancée

Application académique d'analyse automatisée de cahiers des charges et d'aide à la décision architecturale, fonctionnant **100 % en local** grâce à un modèle de Machine Learning (`TF-IDF + Logistic Regression`) et à notre propre réseau neuronal **PyTorch entraîné *from scratch* (`ArchTransformerNet-v1`)**, sans Ollama ni API externe.

---

## Technologies principales

- **Frontend** : Streamlit (`app.py`, `frontend/`) — 7 pages interactives en français
- **Backend** : FastAPI (`backend/`) — API REST locale documentée sur `/docs`
- **Classification FR/NFR** : `scikit-learn` (`models/fr_nfr_classifier.pkl`, 83,91 % d'accuracy sur test)
- **Modèle IA Architecture (From Scratch)** : `PyTorch` (`models/custom_ai/` — `ArchTransformerNet-v1`, 804 143 paramètres, 100 % d'accuracy sur test, MAE scores 0.3876)
- **Diagrammes** : Mermaid.js (Architecture globale, Composants, Déploiement — export `.mmd`, `.svg`, `.png`)
- **Rapports PDF** : `fpdf2` (rapport structuré en 9 sections)
- **Tests** : `pytest` (11/11 tests validés)

---

## Documentation complète

- 📘 [Documentation Technique et Fonctionnelle Complète (Markdown)](documentation/DOCUMENTATION_TECHNIQUE_COMPLETE.md)
- 📄 [Documentation Technique et Fonctionnelle Complète (PDF)](documentation/DOCUMENTATION_TECHNIQUE_COMPLETE.pdf)
- 📊 [Documentation des Datasets (Mendeley Data + Architecture Dataset)](documentation/DOCUMENTATION_DATASETS.md)
- ⚙️ [Guide d'Installation et Configuration (Windows)](documentation/GUIDE_INSTALLATION.md)
- 🧭 [Guide d'Utilisation](documentation/GUIDE_UTILISATION.md)

---

## Démarrage rapide (Windows)

```powershell
# 1. Activer l'environnement virtuel
.\venv\Scripts\Activate.ps1

# 2. Terminal 1 — Lancer le backend FastAPI
.\venv\Scripts\uvicorn.exe backend.main:app --reload --host 127.0.0.1 --port 8000

# 3. Terminal 2 — Lancer l'interface Streamlit
.\venv\Scripts\streamlit.exe run app.py
```

Exécuter les tests automatisés :
```powershell
.\venv\Scripts\pytest.exe -v tests/test_api.py
```
