# Guide d'Utilisation – Agent Architecte Logiciel

Ce guide décrit étape par étape comment lancer et utiliser l'application pour analyser un cahier des charges jusqu'à l'export du rapport PDF.

---

## 1. Démarrage de l'application

Ouvrez **deux terminaux PowerShell** dans le dossier du projet (`c:\Users\moham\Agent_Architecte`).

### Terminal 1 : Backend FastAPI
```powershell
.\venv\Scripts\uvicorn.exe backend.main:app --reload --host 127.0.0.1 --port 8000
```
- API disponible sur : `http://127.0.0.1:8000`
- Documentation interactive Swagger : `http://127.0.0.1:8000/docs`

### Terminal 2 : Frontend Streamlit
```powershell
.\venv\Scripts\streamlit.exe run app.py
```
- Interface web accessible sur : `http://localhost:8501`

---

## 2. Parcours utilisateur (7 sections)

1. **🏠 Accueil**
   - Vérifiez dans la barre latérale que l'indicateur affiche **Backend FastAPI en ligne** et `ArchTransformerNet-v1 (Entraîné)`.
   - Cliquez sur **🚀 Commencer une analyse**.

2. **📄 Importation du cahier des charges**
   - Saisissez le **Nom du projet**.
   - Importez un fichier **.pdf**, **.docx** ou **.txt**.
   - Cliquez sur **👁️ Extraire et prévisualiser le texte** pour vérifier l'extraction, ou directement sur **🔍 Extraire et lancer l'analyse ML**.

3. **📊 Analyse des exigences**
   - Consultez les métriques (total, nombre et pourcentage FR/NFR, confiance moyenne) et le graphique de répartition.
   - Si une exigence est mal classée, modifiez sa colonne **Classification** (`FR` ↔ `NFR`) directement dans le tableau, puis cliquez sur **💾 Appliquer les corrections**.
   - Exportez optionnellement le tableau en **CSV**.

4. **🏛️ Comparaison des architectures**
   - Cliquez sur **🧠 Lancer la comparaison (Modèle IA PyTorch)**.
   - Consultez l'architecture recommandée (**Monolithique**, **Microservices** ou **Serverless**), les technologies suggérées, le tableau comparatif des 7 critères (notes sur 5), les onglets détaillés (avantages, inconvénients, risques) ainsi que les hypothèses et informations manquantes.

5. **📐 Diagrammes**
   - Cliquez sur **🎨 Générer les 3 diagrammes Mermaid**.
   - Naviguez entre les 3 onglets (**Architecture globale**, **Diagramme de composants**, **Diagramme de déploiement**).
   - Exportez chaque diagramme en **SVG**, **PNG** ou **.mmd**.

6. **📑 Rapport**
   - Vérifiez la prévisualisation des 9 sections.
   - Cliquez sur **📄 Générer le PDF** puis sur **⬇️ Télécharger le rapport PDF**.

7. **🧠 Modèle IA (From Scratch)**
   - Présentez devant un jury l'architecture du réseau neuronal (`ArchTransformerNet-v1`), le nombre de paramètres (`804 143`), la taille du vocabulaire (`2 999`), les courbes d'apprentissage (`train_loss` vs `val_loss`, `accuracy`), la matrice de confusion et les scores de test.
   - Utilisez le bouton **🔄 Réentraîner le modèle from scratch** si vous souhaitez relancer l'entraînement depuis l'interface.
