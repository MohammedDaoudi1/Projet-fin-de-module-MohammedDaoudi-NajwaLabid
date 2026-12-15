# Documentation des Datasets – Agent Architecte Logiciel

Ce document détaille l'origine, la structure, le prétraitement et la répartition des deux datasets utilisés dans le projet **Agent Architecte Logiciel – Conception Avancée**.

---

## 1. Dataset 1 : `dataset/FR_NFR_Dataset.xlsx` (Classification FR / NFR)

### 1.1 Provenance
- **Source officielle** : [FR_NFR_dataset – Mendeley Data](https://data.mendeley.com/datasets/4ysx9fyzv4/1)
- **Format** : Fichier Excel (`.xlsx`), `540 685` octets.
- **Usage dans le projet** :
  1. Entraînement et évaluation du classificateur Machine Learning (`TF-IDF + Logistic Regression`, sauvegardé dans `models/fr_nfr_classifier.pkl`).
  2. Alimentation directe de 300 cahiers des charges réels pour l'entraînement du modèle Deep Learning `ArchTransformerNet-v1`.

### 1.2 Structure et volumétrie
- **Colonnes** :
  - `Requirement Text` : texte de l'exigence logicielle (en anglais).
  - `Type` : étiquette cible (`FR` ou `NFR`).
- **Dimensions initiales** : `6 117` lignes, `2` colonnes.
- **Après nettoyage** (`dropna`, suppression des chaînes vides dans `train_model.py`) : **`6 086` exigences valides** :
  - **`FR` (Functional Requirements)** : `3 964` exemples (`65,13 %`)
  - **`NFR` (Non-Functional Requirements)** : `2 122` exemples (`34,87 %`)

### 1.3 Découpage Train / Test (`train_model.py`)
Split stratifié **80 % / 20 %** (`random_state=42`, `stratify=y`) :
- **Entraînement** : `4 868` exigences
- **Test** : `1 218` exigences (Accuracy obtenue : **83,91 %**)

---

## 2. Dataset 2 : `datasets/architecture_dataset.json` (Modèle IA `ArchTransformerNet-v1`)

### 2.1 Provenance et distinction des données
Contrairement à `FR_NFR_Dataset.xlsx` où `1 ligne = 1 exigence`, ce dataset modélise **des cahiers des charges complets** (`1 exemple = plusieurs FR + plusieurs NFR + décisions d'architecture`). Il est généré de manière reproductible par [training/prepare_dataset.py](file:///c:/Users/moham/Agent_Architecte/training/prepare_dataset.py) à partir de **trois sources clairement identifiées** (`source_type`) :

| Type de source (`source_type`) | Nombre d'exemples | Origine exacte |
| :--- | :---: | :--- |
| `curated_base` | **15** | Archétypes rédigés manuellement (5 par architecture : e-commerce, santé, FinTech, IoT, SaaS, etc.). |
| `real_fr_nfr_dataset_grounded` | **300** | Cahiers des charges construits à partir d'**exigences réelles** tirées de `FR_NFR_Dataset.xlsx` (Mendeley Data) combinées à des signaux architecturaux et à une détection de composants par mots-clés. |
| `synthetic_augmented` | **285** | Variations bilingues (FR / EN) générées de manière contrôlée avec perturbations réalistes (`±1`) des notes de critères. |
| **Total** | **600** | **100 % traçable et reproductible** (`seed=42`). |

### 2.2 Structure d'un exemple JSON
Chaque enregistrement contient :
- `id` : identifiant unique (`curated_001`, `excel_0001`, `synth_0001`).
- `source_type` : provenance exacte de l'exemple.
- `domain`, `language` (`fr` ou `en`).
- `fr` : liste d'exigences fonctionnelles (`list[str]`).
- `nfr` : liste d'exigences non fonctionnelles (`list[str]`).
- `recommended_architecture` : classe cible parmi `Monolithique`, `Microservices`, `Serverless`.
- `scores` : matrice `3 × 7` des notes (de `1` à `5`) pour chacune des 3 architectures sur les 7 critères (`cout`, `performance`, `scalabilite`, `securite`, `maintenabilite`, `complexite_developpement`, `disponibilite`).
- `components` : étiquettes multi-label parmi **13 composants techniques** (`auth`, `catalog_search`, `orders_transactions`, `payments`, `analytics_reporting`, `notifications`, `realtime_events`, `media_storage`, `admin_panel`, `api_gateway`, `cache_redis`, `async_queue`, `audit_security`).
- `risks` : étiquettes multi-label parmi **9 risques / informations manquantes** (`high_concurrency`, `strict_security`, `low_budget`, `rapid_mvp`, `distributed_complexity`, `cold_start_risk`, `missing_sla`, `missing_budget`, `missing_team_size`).

### 2.3 Répartition des classes et splits (`70 % / 15 % / 15 %`)
- **Distribution globale équilibrée** :
  - `Monolithique` : **200** exemples (`33,33 %`)
  - `Microservices` : **200** exemples (`33,33 %`)
  - `Serverless` : **200** exemples (`33,33 %`)
- **Fichiers générés dans `datasets/`** :
  - `datasets/train.json` : **420 exemples** (140 par classe) — utilisé pour construire le vocabulaire (`2 999` tokens) et entraîner le modèle.
  - `datasets/validation.json` : **90 exemples** (30 par classe) — utilisé pour la sélection du meilleur checkpoint (`val_loss = 0.5753`).
  - `datasets/test.json` : **90 exemples** (30 par classe) — utilisé pour l'évaluation finale (`architecture_accuracy = 1.0`, `score_mae = 0.3876`).

---

## 3. Reproductibilité

Pour régénérer les splits et réentraîner les deux modèles :

```powershell
# 1. Réentraîner le classificateur FR/NFR sur FR_NFR_Dataset.xlsx
.\venv\Scripts\python.exe train_model.py

# 2. Régénérer datasets/*.json et réentraîner ArchTransformerNet-v1
.\venv\Scripts\python.exe -m training.train
```
