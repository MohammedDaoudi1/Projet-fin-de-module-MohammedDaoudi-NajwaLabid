# Documentation Technique et Fonctionnelle Complète

**Projet :** Agent Architecte Logiciel – Conception Avancée  
**Version :** 3.0 (Modèle IA PyTorch entraîné *from scratch*, sans Ollama ni API externe)  
**Plateforme cible :** Windows (Python 3.13, exécution 100 % locale)  

---

## Table des matières

1. [Chapitre 1 : Présentation générale du projet](#chapitre-1--présentation-générale-du-projet)
2. [Chapitre 2 : Architecture globale](#chapitre-2--architecture-globale)
3. [Chapitre 3 : Étude détaillée de notre modèle IA](#chapitre-3--étude-détaillée-de-notre-modèle-ia)
4. [Chapitre 4 : Système de classification des exigences](#chapitre-4--système-de-classification-des-exigences)
5. [Chapitre 5 : Analyse et comparaison des architectures logicielles](#chapitre-5--analyse-et-comparaison-des-architectures-logicielles)
6. [Chapitre 6 : Génération des diagrammes Mermaid](#chapitre-6--génération-des-diagrammes-mermaid)
7. [Chapitre 7 : Génération des rapports PDF](#chapitre-7--génération-des-rapports-pdf)
8. [Chapitre 8 : Backend FastAPI](#chapitre-8--backend-fastapi)
9. [Chapitre 9 : Frontend Streamlit](#chapitre-9--frontend-streamlit)
10. [Chapitre 10 : Organisation du code source](#chapitre-10--organisation-du-code-source)
11. [Chapitre 11 : Installation et configuration](#chapitre-11--installation-et-configuration)
12. [Chapitre 12 : Exécution de l'application](#chapitre-12--exécution-de-lapplication)
13. [Chapitre 13 : Tests et validation](#chapitre-13--tests-et-validation)
14. [Chapitre 14 : Sécurité et limitations](#chapitre-14--sécurité-et-limitations)
15. [Chapitre 15 : Conclusion et perspectives](#chapitre-15--conclusion-et-perspectives)

---

## Chapitre 1 : Présentation générale du projet

### 1.1 Contexte et problématique
Dans le cadre de la conception logicielle en cycle d'ingénieur, le passage d'un cahier des charges textuel à une architecture logicielle justifiée demande une double expertise :
1. Identifier et catégoriser les exigences fonctionnelles (**FR**) et non fonctionnelles (**NFR**).
2. Évaluer objectivement les compromis entre styles architecturaux (**Monolithique**, **Microservices**, **Serverless**) selon des critères techniques et économiques mesurables.

### 1.2 Objectifs généraux et spécifiques
- **Objectif général** : Concevoir un assistant intelligent local capable d'automatiser l'analyse d'un cahier des charges jusqu'à la production des diagrammes et d'un rapport PDF prêt pour la prise de décision.
- **Objectifs spécifiques** :
  - Extraire et nettoyer les exigences depuis des fichiers **PDF**, **DOCX** et **TXT**.
  - Classifier chaque exigence en `FR` ou `NFR` avec score de confiance et possibilité de correction manuelle.
  - Remplacer toute dépendance à des LLM externes ou serveurs locaux tiers (suppression totale d'Ollama/Llama) par un **modèle neuronal PyTorch conçu, tokenisé et entraîné *from scratch*** (`ArchTransformerNet-v1`).
  - Générer automatiquement trois diagrammes **Mermaid** cohérents avec les prédictions structurées du modèle.
  - Produire un **rapport PDF** professionnel en 9 sections.

### 1.3 Solution proposée et utilisateurs concernés
L'application adopte une architecture découplée **Frontend Streamlit ↔ Backend FastAPI** embarquant deux moteurs complémentaires :
- Un classificateur ML supervisé (`TF-IDF + Logistic Regression`) pour la catégorisation `FR/NFR`.
- Un réseau neuronal Transformer multi-tâches PyTorch (`ArchTransformerNet-v1`, 804 143 paramètres) pour l'évaluation architecturale, la notation des 7 critères, l'identification des composants et la détection des risques.

**Utilisateurs concernés :** étudiants/jurys académiques, architectes logiciels juniors, chefs de projet techniques et analystes métier.

**Environnement d'exécution :** Windows, Python `3.13.2`, exécution CPU locale (`MODEL_DEVICE=cpu`), sans connexion réseau requise en phase d'inférence.

---

## Chapitre 2 : Architecture globale

### 2.1 Vue d'ensemble des couches
- **Frontend (`app.py`, `frontend/`)** : Interface web interactive en 7 pages sous Streamlit. Elle ne contient aucune logique ML/DL et communique exclusivement avec FastAPI via HTTP (`requests`).
- **Backend (`backend/`)** : API REST FastAPI exposant les routes `/requirements/*`, `/architecture/*`, `/report/pdf` et `/health`.
- **Pipeline documentaire (`backend/services/document_service.py`)** : Extraction brute (`pypdf`, `python-docx`, décodage TXT) et découpage par expressions régulières en exigences unitaires.
- **Classification ML (`backend/services/ml_service.py`)** : Chargement du pipeline `models/fr_nfr_classifier.pkl` et inférence unitaire ou en lot avec calcul des statistiques.
- **Moteur IA From Scratch (`models/custom_ai/`)** : Chargement des poids `arch_transformer.pt` et du vocabulaire `vocab.json` au démarrage du backend.
- **Génération Mermaid & PDF (`diagram_service.py`, `report_service.py`)** : Construction dynamique de 3 graphes Mermaid à partir des sorties structurées du Transformer, et mise en page PDF via `fpdf2`.

### 2.2 Diagramme d'architecture globale

```mermaid
flowchart TD
  User["Utilisateur / Jury"] --> ST["Frontend Streamlit (app.py)"]
  ST -->|"HTTP JSON / Multipart (api_client.py)"| API["Backend FastAPI (backend/main.py)"]
  API --> DocSvc["Extraction PDF/DOCX/TXT (document_service.py)"]
  API --> MLSvc["Classificateur FR/NFR (ml_service.py)"]
  API --> AISvc["Moteur IA PyTorch (CustomArchitectureEngine)"]
  AISvc --> Tok["ArchitectureTokenizer (vocab.json)"]
  AISvc --> Net["ArchTransformerNet-v1 (arch_transformer.pt)"]
  AISvc --> Diag["Générateur Mermaid (build_mermaid_diagrams)"]
  API --> PDF["Générateur PDF fpdf2 (report_service.py)"]
```

---

## Chapitre 3 : Étude détaillée de notre modèle IA

### 3.1 Choix de l'architecture
Sur une machine CPU (8 cœurs AMD64, sans GPU dédié), entraîner un LLM génératif autorégressif de plusieurs dizaines de millions de paramètres *from scratch* est irréaliste. Nous avons donc conçu un **Encodeur Transformer Multi-Tâches spécialisé** (`ArchTransformerNet-v1`) :
- **Avantages** : convergence rapide sur CPU (~11 min pour 35 époques), taille compacte (804 143 paramètres), sorties structurées et déterministes (aucune hallucination syntaxique JSON), séparation nette des 4 tâches décisionnelles.
- **Limitations** : le modèle ne génère pas de prose libre en langage naturel comme un LLM généraliste ; les textes descriptifs et justifications s'appuient sur des gabarits paramétrés par les probabilités, scores et étiquettes prédits par le réseau.

### 3.2 Architecture neuronale (`models/custom_ai/architecture.py`)
Tous les poids sont initialisés aléatoirement dans `_init_weights_from_scratch()` via `nn.init.xavier_uniform_` (couches linéaires) et `nn.init.normal_(std=0.02)` (embeddings, vecteur `<PAD>` mis à zéro). **Aucun poids préentraîné n'est utilisé.**

| Composant | Détails techniques | Dimensions |
| :--- | :--- | :--- |
| Entrée | `input_ids`, `attention_mask` | `(B, 192)` |
| `TokenEmbedding` | `nn.Embedding(2999, 128, padding_idx=0)` | `(B, 192, 128)` |
| `PositionalEncoding` | Encodage sinusoïdal fixe | `(B, 192, 128)` |
| `TransformerEncoder` | 3 couches, `nhead=4`, `dim_ff=256`, `GELU`, `dropout=0.15` | `(B, 192, 128)` |
| `AttentionPooling` | Pondération apprise masquée (`attention_mask == 0` → `-1e9`) | `(B, 128)` |
| `shared_proj` | `Linear(128, 128) → GELU → Dropout(0.15)` | `(B, 128)` |
| Tête 1 (`arch_head`) | `Linear(128, 3)` (Monolithique, Microservices, Serverless) | `(B, 3)` |
| Tête 2 (`score_head`) | `Linear(128, 21) → 1 + 4 * Sigmoid` | `(B, 3, 7)` |
| Tête 3 (`component_head`) | `Linear(128, 13)` (multi-label composants) | `(B, 13)` |
| Tête 4 (`risk_head`) | `Linear(128, 9)` (multi-label risques / infos manquantes) | `(B, 9)` |

**Nombre total de paramètres :** `804 143` (tous entraînables).

```mermaid
flowchart TD
  In["input_ids + attention_mask (B, 192)"] --> Emb["Embedding (2999 x 128) + PositionalEncoding"]
  Emb --> Enc["TransformerEncoder x3 (d_model=128, nhead=4, ff=256)"]
  Enc --> Pool["Masked AttentionPooling (B, 128)"]
  Pool --> Proj["Projection Partagée GELU (B, 128)"]
  Proj --> H1["Tête Architecture (B, 3)"]
  Proj --> H2["Tête Scores 3x7 (B, 3, 7)"]
  Proj --> H3["Tête Composants (B, 13)"]
  Proj --> H4["Tête Risques (B, 9)"]
```

### 3.3 Tokenizer (`models/custom_ai/tokenizer.py`)
- **Normalisation** : passage en minuscules et suppression des diacritiques Unicode (`NFKD`).
- **Tokenisation** : extraction par regex `r"<(?:fr|nfr|bos|eos|pad|unk)>|[a-z0-9_]+|[%<>]"`.
- **Tokens spéciaux** : `<PAD>: 0`, `<UNK>: 1`, `<BOS>: 2`, `<EOS>: 3`, `<FR>: 4`, `<NFR>: 5`.
- **Format d'entrée** : `format_requirements_input(fr, nfr)` préfixe chaque exigence par `<FR>` ou `<NFR>`.
- **Vocabulaire** : construit exclusivement sur `datasets/train.json` (`min_freq=1`), atteignant **2 999 tokens** sauvegardés dans `models/custom_ai/vocabulary/vocab.json`.
- **Encodage / Décodage** : encadre par `<BOS>` et `<EOS>`, complète ou tronque à `max_length=192` et génère `attention_mask` (`1` pour token réel, `0` pour `<PAD>`).

### 3.4 Dataset (`training/prepare_dataset.py`, `datasets/`)
Le dataset complet `datasets/architecture_dataset.json` totalise **600 cahiers des charges** équilibrés (**200 Monolithique**, **200 Microservices**, **200 Serverless**), avec distinction stricte de provenance :
1. **15 archétypes curés (`curated_base`)** : scénarios d'architecture rédigés manuellement (5 par classe).
2. **300 exemples ancrés dans des données réelles (`real_fr_nfr_dataset_grounded`)** : générés en combinant des exigences FR et NFR réelles extraites de `dataset/FR_NFR_Dataset.xlsx` (importé depuis [FR_NFR_dataset – Mendeley Data](https://data.mendeley.com/datasets/4ysx9fyzv4/1), 6 086 lignes valides : 3 964 FR, 2 122 NFR) avec des signaux architecturaux et une inférence de composants par mots-clés.
3. **285 variations synthétiques contrôlées (`synthetic_augmented`)** : combinaisons bilingues FR/EN avec perturbations réalistes des notes (`±1`).

**Répartition stratifiée (70 % / 15 % / 15 %) :**
- `datasets/train.json` : **420 exemples**
- `datasets/validation.json` : **90 exemples**
- `datasets/test.json` : **90 exemples**

### 3.5 Entraînement (`models/custom_ai/trainer.py`, `training/train.py`)
- **Fonction de perte multi-tâches** (`compute_multitask_loss`) :
  $$\mathcal{L} = \mathcal{L}_{\text{CE}}(\text{arch}) + 0.5 \cdot \mathcal{L}_{\text{MSE}}(\text{scores}) + 0.6 \cdot \mathcal{L}_{\text{BCE}}(\text{composants}) + 0.4 \cdot \mathcal{L}_{\text{BCE}}(\text{risques})$$
- **Optimiseur & Scheduler** : `AdamW` (`lr = 1.5e-3`, `weight_decay = 1e-4`) + `CosineAnnealingLR(T_max=35)` + gradient clipping (`max_norm=1.0`).
- **Hyperparamètres** : `batch_size = 16`, `epochs = 35`, `seed = 42`, matériel **CPU** (`683.45 s` d'entraînement total).
- **Sauvegarde** : sélection du meilleur checkpoint sur `val_loss` dans `models/custom_ai/weights/arch_transformer.pt`.

### 3.6 Évaluation (`models/custom_ai/evaluator.py`)
Évolution réelle observée dans `models/custom_ai/weights/training_history.json` :
- **Époque 1** : `train_loss = 2.2992`, `val_loss = 2.0039`, `train_acc = 0.3190`, `val_acc = 0.3333`
- **Époque 32 (meilleur modèle)** : `train_loss = 0.5807`, `val_loss = 0.5753`, `train_acc = 1.0000`, `val_acc = 1.0000`
- **Époque 35** : `train_loss = 0.5823`, `val_loss = 0.5753`, `val_score_mae = 0.4135`, `val_component_f1 = 0.6095`

**Résultats expérimentaux sur le jeu de test (`datasets/test.json`, 90 exemples) :**

| Métrique | Valeur mesurée |
| :--- | :--- |
| `architecture_accuracy` | **1.0000** (100 %) |
| `score_mae` (échelle 1–5) | **0.3876** |
| `score_rmse` | **0.5834** |
| `component_micro_f1` | **0.6058** |
| `risk_micro_f1` | **0.8750** |
| Matrice de confusion | `[[30, 0, 0], [0, 30, 0], [0, 0, 30]]` |

**Limites identifiées :** le `component_micro_f1` à `0.6058` s'explique par la grande diversité lexicale des exigences réelles de `FR_NFR_Dataset.xlsx` (6 086 phrases) et par le seuil fixe `MODEL_CONFIDENCE_THRESHOLD=0.50`. Par ailleurs, l'accuracy de 100 % sur le jeu de test reflète une bonne séparation sur le corpus construit, mais reste liée à la taille modérée du dataset (600 exemples).

### 3.7 Inférence (`models/custom_ai/inference.py`)
1. `CustomArchitectureEngine.predict_architecture(fr, nfr)` formate les listes FR/NFR avec `<FR>` et `<NFR>`.
2. Le tokenizer encode la séquence sur 192 tokens.
3. Le réseau prédit `arch_logits`, `score_preds`, `component_logits` et `risk_logits` sous `torch.no_grad()`.
4. `softmax` fournit les probabilités par architecture ; `sigmoid` filtre les composants et risques dépassant `0.50`.

**Exemple réel d'inférence exécuté sur le modèle :**
- **Entrée FR** : `["The system shall allow users to create an account and login.", "Customers can search products and place orders.", "The system shall process online payments."]`
- **Entrée NFR** : `["The platform must support 10,000 concurrent users with 99.99% availability.", "All sensitive data must be encrypted."]`
- **Sortie observée** :
  - Architecture recommandée : `Monolithique` (`99.92 %`, Microservices `0.05 %`, Serverless `0.04 %`)
  - Composants activés : `auth` (`0.643`), `cache_redis` (`0.864`)
  - Risques détectés : `low_budget`, `rapid_mvp`

---

## Chapitre 4 : Système de classification des exigences

- **Définitions** : `FR` (Functional Requirement : ce que le système fait) vs `NFR` (Non-Functional Requirement : performance, sécurité, disponibilité, ergonomie, contraintes).
- **Données et entraînement (`train_model.py`)** : 6 086 lignes valides issues de `dataset/FR_NFR_Dataset.xlsx` (3 964 FR, 2 122 NFR), split stratifié 80/20 (`4 868` train / `1 218` test).
- **Pipeline ML** : `TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), max_features=10000)` + `LogisticRegression(max_iter=1000, class_weight="balanced")`. Accuracy mesurée sur test : **0.8391** (83,91 %).
- **Prédiction et confiance (`backend/services/ml_service.py`)** : `classify_requirement` et `classify_requirements_batch` retournent la classe prédite et `max(predict_proba) * 100`.
- **Correction manuelle et statistiques** : Dans Streamlit (`app.py`), `st.data_editor` permet de basculer manuellement toute exigence entre `FR` et `NFR`. Les compteurs, pourcentages et graphiques sont recalculés dynamiquement avant l'envoi vers le module d'architecture.

---

## Chapitre 5 : Analyse et comparaison des architectures logicielles

Le système compare systématiquement **Monolithique**, **Microservices** et **Serverless** selon **7 critères** notés de 1 à 5 :
1. `cout` (Coût)
2. `performance` (Performance)
3. `scalabilite` (Scalabilité)
4. `securite` (Sécurité)
5. `maintenabilite` (Maintenabilité)
6. `complexite_developpement` (Complexité de développement — 5 = simple)
7. `disponibilite` (Disponibilité)

**Mécanisme réel :** `ArchTransformerNet-v1` prédit directement la matrice `(3, 7)` de notes continues bornées dans `[1, 5]` (arrondies à l'entier pour l'affichage), les probabilités softmax des 3 architectures, les composants techniques (`COMPONENT_TAGS`) et les risques/informations manquantes (`RISK_TAGS` : `high_concurrency`, `strict_security`, `low_budget`, `rapid_mvp`, `distributed_complexity`, `cold_start_risk`, `missing_sla`, `missing_budget`, `missing_team_size`). Les avantages, inconvénients et technologies recommandées sont ensuite assemblés de manière déterministe à partir de ces prédictions.

---

## Chapitre 6 : Génération des diagrammes Mermaid

La fonction `build_mermaid_diagrams(analysis, fr, nfr)` dans `models/custom_ai/inference.py` transforme les sorties structurées du modèle neuronal (`recommended_architecture.name` et `predicted_components`) en 3 graphes Mermaid valides (`flowchart TD` / `flowchart LR`) :
1. **`global_architecture`** : adapte la topologie selon l'architecture recommandée (modules internes + DB unique pour Monolithique, API Gateway + services/DB séparées pour Microservices, API Gateway + fonctions FaaS + stockage managé pour Serverless).
2. **`component_diagram`** : génère les nœuds des composants métier et d'infrastructure réellement activés (`auth`, `cache_redis`, `async_queue`, `api_gateway`, etc.) et leurs liaisons.
3. **`deployment_diagram`** : génère les nœuds d'infrastructure (VM/Conteneur unique, Cluster Kubernetes, ou Plateforme Cloud Managée).

**Exemple réel généré par `build_mermaid_diagrams` :**
```mermaid
flowchart TD
  Users["Utilisateurs / Clients"] --> UI["Interface Web (Streamlit / Frontend)"]
  UI --> Mono["Application Monolithique Modulaire"]
  subgraph Core["Modules Internes"]
    AuthService["Authentification & RBAC"]
  end
  Mono --> Core
  Core --> MainDB[("Base de Données Relationnelle")]
  Core --> Cache["Cache Redis"]
```

---

## Chapitre 7 : Génération des rapports PDF

Le service `backend/services/report_service.py` utilise **`fpdf2`** (`ArchitectReportPDF`) avec police Unicode Windows (`arial.ttf` / `consola.ttf` et fallback Latin-1) pour générer un rapport téléchargeable depuis Streamlit (`POST /report/pdf`).

**Les 9 sections du rapport :**
1. Présentation du projet
2. Résumé du cahier des charges
3. Liste des exigences fonctionnelles
4. Liste des exigences non fonctionnelles
5. Statistiques de classification (tableau Nombre / Pourcentage)
6. Comparaison des architectures (tableau des 7 notes/5 + détails avantages, inconvénients, risques, justification)
7. Architecture recommandée et justification (technologies, hypothèses, informations manquantes)
8. Diagrammes générés (code source Mermaid des 3 diagrammes)
9. Conclusion

---

## Chapitre 8 : Backend FastAPI

Toutes les routes supportent une garde optionnelle par header `X-API-Key` si `APP_API_KEY` est défini dans `.env`.

| Méthode | URL | Description | Requête / Paramètres | Réponse / Erreurs |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | État de base de l'API | Aucun | `{"message", "status": "online"}` |
| `GET` | `/health` | Santé + état du modèle PyTorch | Aucun | `{"status", "custom_ai_model", "custom_ai_ready", "total_parameters"}` |
| `POST` | `/requirements/analyze` | Classifie une exigence | `{"text": "..."}` | `{"requirement", "classification", "confidence"}` / `400` si vide |
| `POST` | `/requirements/analyze-batch` | Classifie un lot + stats | `{"requirements": [...]}` | `{"requirements": [...], "statistics": {...}}` / `400` si vide |
| `POST` | `/requirements/extract` | Extrait texte + candidates | `file` (PDF/DOCX/TXT) | `{"filename", "extracted_text", "candidate_requirements", "candidate_count"}` / `400` |
| `POST` | `/requirements/upload` | Extrait + classifie en lot | `file` (PDF/DOCX/TXT) | `{"filename", "extracted_text", "requirements", "statistics"}` / `400` |
| `POST` | `/architecture/compare` | Compare les 3 architectures | `{"fr": [...], "nfr": [...]}` | `{"status": "success", "architecture_analysis": {...}}` / `400`, `500` |
| `POST` | `/architecture/diagram` | Génère 3 diagrammes Mermaid | `{"fr": [], "nfr": [], "analysis": {...}}` | `{"status": "success", "analysis": {...}, "diagrams": {...}}` / `400`, `500` |
| `GET` | `/architecture/model-info` | Métadonnées, courbes et scores | Aucun | JSON complet (`model_name`, `dataset`, `training`, `evaluation`) |
| `POST` | `/architecture/retrain` | Réentraîne le modèle *from scratch* | Aucun | `{"status": "success", "training": {...}, "evaluation": {...}}` / `500` |
| `POST` | `/report/pdf` | Génère le rapport PDF | `ReportRequest` JSON | Flux binaire `application/pdf` / `500` |

---

## Chapitre 9 : Frontend Streamlit

L'interface (`app.py`) est structurée en **7 pages** accessibles depuis la barre latérale (qui affiche également l'état du backend et du modèle `ArchTransformerNet-v1`) :

1. **🏠 Accueil** : présentation de la plateforme, des 3 étapes et bouton de démarrage rapide.
2. **📄 Importation du cahier des charges** : saisie du nom du projet, import PDF/DOCX/TXT, prévisualisation (`POST /requirements/extract`) ou analyse directe (`POST /requirements/upload`).
3. **📊 Analyse des exigences** : KPI (total, FR %, NFR %, confiance moyenne), graphique en barres, filtrage, tableau éditable `st.data_editor` pour correction manuelle et export CSV.
4. **🏛️ Comparaison des architectures** : lancement de l'inférence (`POST /architecture/compare`), encart de recommandation, tableau et graphique des 7 critères, onglets détaillés (avantages/inconvénients/risques), hypothèses et informations manquantes.
5. **📐 Diagrammes** : génération (`POST /architecture/diagram`), 3 onglets avec rendu Mermaid.js (`frontend/mermaid_component.py`) et boutons d'export **SVG**, **PNG** et **.mmd**.
6. **📑 Rapport** : prévisualisation des 9 sections et téléchargement du PDF (`POST /report/pdf`).
7. **🧠 Modèle IA (From Scratch)** : fiche d'identité du modèle, hyperparamètres, statistiques du dataset, courbes d'apprentissage (`train_loss` vs `val_loss`, `train_accuracy` vs `val_accuracy`), métriques de test, matrice de confusion et bouton **Réentraîner le modèle from scratch**.

*(Aucune capture d'écran statique n'est incluse dans ce dépôt ; l'interface se visualise en direct sur `http://localhost:8501`.)*

---

## Chapitre 10 : Organisation du code source

```text
Agent_Architecte/
├── .env                                  # Variables d'environnement locales
├── .gitignore                            # Exclusions Git
├── pytest.ini                            # Configuration pytest (testpaths, pythonpath)
├── requirements.txt                      # Dépendances Python exactes
├── README.md                             # Synthèse et liens vers la documentation
├── app.py                                # Frontend Streamlit (7 pages)
├── train_model.py                        # Entraînement du classifieur ML FR/NFR
├── test_model.py                         # Vérification rapide du classifieur ML
├── backend/
│   ├── config.py                         # Classe Settings (.env)
│   ├── main.py                           # Application FastAPI et /health
│   ├── routes/
│   │   ├── requirements.py               # Endpoints d'extraction et classification
│   │   ├── architecture.py               # Endpoints comparaison, diagrammes, model-info, retrain
│   │   └── report.py                     # Endpoint export PDF
│   └── services/
│       ├── document_service.py           # Extraction PDF, DOCX, TXT et découpage
│       ├── ml_service.py                 # Inférence ML FR/NFR et statistiques
│       ├── llm_service.py                # Pont vers CustomArchitectureEngine
│       ├── diagram_service.py            # Pont vers build_mermaid_diagrams
│       └── report_service.py             # Génération PDF 9 sections (fpdf2)
├── frontend/
│   ├── api_client.py                     # Client HTTP vers FastAPI
│   └── mermaid_component.py              # Composant HTML/JS Mermaid + export SVG/PNG
├── models/
│   ├── fr_nfr_classifier.pkl             # Pipeline scikit-learn sauvegardé
│   └── custom_ai/
│       ├── __init__.py
│       ├── config.py                     # Hyperparamètres et listes de tags
│       ├── tokenizer.py                  # ArchitectureTokenizer
│       ├── architecture.py               # ArchTransformerNet (PyTorch)
│       ├── model.py                      # Save/Load checkpoints (.pt)
│       ├── dataset.py                    # ArchitectureDataset (PyTorch)
│       ├── trainer.py                    # Boucle d'entraînement et perte multi-tâches
│       ├── evaluator.py                  # Évaluation sur jeu de test
│       ├── inference.py                  # Inférence et générateur Mermaid
│       ├── vocabulary/vocab.json         # Vocabulaire (2 999 tokens)
│       └── weights/
│           ├── arch_transformer.pt       # Poids PyTorch entraînés
│           ├── training_history.json     # Courbes d'apprentissage (35 époques)
│           └── evaluation_report.json    # Métriques de test
├── training/
│   ├── prepare_dataset.py                # Construction & split 70/15/15 du dataset
│   ├── train.py                          # Pipeline complet train + eval
│   └── evaluate.py                       # Évaluation seule
├── dataset/
│   └── FR_NFR_Dataset.xlsx               # Corpus brut de 6 086 exigences FR/NFR
├── datasets/
│   ├── architecture_dataset.json         # Dataset complet (600 exemples)
│   ├── train.json / validation.json / test.json
├── tests/
│   └── test_api.py                       # 11 tests automatisés Pytest
└── documentation/                        # Documentation technique et guides
```

---

## Chapitre 11 : Installation et configuration (Windows)

1. **Prérequis** : Python `3.13` installé sous Windows.
2. **Création et activation de l'environnement virtuel** :
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. **Installation des dépendances** :
   ```powershell
   pip install -r requirements.txt
   ```
4. **Configuration `.env`** :
   ```env
   API_URL=http://127.0.0.1:8000
   ML_MODEL_PATH=models/fr_nfr_classifier.pkl
   MODEL_PATH=models/custom_ai/weights/arch_transformer.pt
   VOCAB_PATH=models/custom_ai/vocabulary/vocab.json
   MODEL_DEVICE=cpu
   MODEL_MAX_LENGTH=192
   MODEL_CONFIDENCE_THRESHOLD=0.50
   ```
5. **Entraînement des modèles (si poids absents)** :
   ```powershell
   .\venv\Scripts\python.exe train_model.py
   .\venv\Scripts\python.exe -m training.train
   ```

---

## Chapitre 12 : Exécution de l'application

1. Activer `.\venv\Scripts\Activate.ps1`.
2. **Terminal 1 (Backend FastAPI)** :
   ```powershell
   .\venv\Scripts\uvicorn.exe backend.main:app --reload --host 127.0.0.1 --port 8000
   ```
3. Vérifier l'API sur `http://127.0.0.1:8000/health` ou Swagger sur `http://127.0.0.1:8000/docs`.
4. **Terminal 2 (Frontend Streamlit)** :
   ```powershell
   .\venv\Scripts\streamlit.exe run app.py
   ```
5. Dans l'interface (`http://localhost:8501`), suivre le parcours : **Importation** → **Analyse des exigences** (correction manuelle possible) → **Comparaison des architectures** → **Diagrammes** (export SVG/PNG/MMD) → **Rapport** (téléchargement PDF) → **Modèle IA** (inspection des courbes).

---

## Chapitre 13 : Tests et validation

Commande exécutée : `.\venv\Scripts\pytest.exe -v tests/test_api.py`  
Résultat réel observé : **11 passed in 12.76s**.

| Test | Objet vérifié | Résultat |
| :--- | :--- | :--- |
| `test_no_ollama_dependency` | Absence d'`ollama` dans `sys.modules` et suppression des anciens fichiers | PASSED |
| `test_health_and_home` | `/`, `/health`, modèle prêt, `total_parameters > 0` | PASSED |
| `test_custom_tokenizer_and_weights` | Chargement poids, vocabulaire > 20, encodage longueur 192 | PASSED |
| `test_single_requirement_analyze` | `POST /requirements/analyze` (FR/NFR + confiance) | PASSED |
| `test_batch_requirement_analyze` | `POST /requirements/analyze-batch` + somme pourcentages = 100 % | PASSED |
| `test_upload_txt_document` | Extraction et classification d'un fichier `.txt` | PASSED |
| `test_upload_docx_document` | Extraction et classification d'un fichier `.docx` | PASSED |
| `test_upload_invalid_extension` | Rejet HTTP 400 pour `.exe` | PASSED |
| `test_architecture_compare_and_diagrams_custom_ai` | Inférence PyTorch + 3 diagrammes Mermaid valides | PASSED |
| `test_model_info_endpoint` | `GET /architecture/model-info` (600 exemples, 90 test) | PASSED |
| `test_pdf_report_generation` | `POST /report/pdf` retourne un PDF valide (`%PDF`) | PASSED |

De plus, `.\venv\Scripts\python.exe test_model.py` s'est exécuté avec succès (code 0).

---

## Chapitre 14 : Sécurité et limitations

- **Sécurité** : traitement 100 % local sans fuite de données vers des API externes ; validation stricte des extensions importées (`.pdf`, `.docx`, `.txt`) ; garde optionnelle `X-API-Key` dans FastAPI ; aucune clé secrète exposée dans l'interface.
- **Limitations** :
  - `ArchTransformerNet-v1` est entraîné sur 600 cahiers des charges (dont 285 synthétiques et 300 ancrés dans `FR_NFR_Dataset.xlsx`) ; sa généralisation à des domaines très éloignés ou très longs (>192 tokens) reste bornée.
  - Les textes de description, avantages et inconvénients sont structurés à partir des étiquettes prédites et ne constituent pas une rédaction libre générée mot à mot.
  - L'export SVG/PNG côté navigateur s'appuie sur le chargement de Mermaid.js v11 via CDN (`cdn.jsdelivr.net`), bien que l'export `.mmd` et le PDF fonctionnent hors ligne.

---

## Chapitre 15 : Conclusion et perspectives

Ce projet démontre la faisabilité d'un **Agent Architecte Logiciel autonome, local et explicable**, combinant un classificateur ML classique (`83.91 %` d'accuracy FR/NFR) et un **Encodeur Transformer Multi-Tâches PyTorch entraîné *from scratch*** (`804 143` paramètres, `100 %` d'accuracy architecturale et `0.3876` de MAE sur les notes sur le jeu de test).

**Perspectives d'évolution :**
1. Enrichir le dataset avec des cahiers des charges industriels annotés par des architectes humains.
2. Embarquer localement le script `mermaid.min.js` pour rendre le rendu graphique 100 % hors ligne.
3. Ajouter l'export direct des diagrammes rendus en images intégrées dans le rapport PDF final.
