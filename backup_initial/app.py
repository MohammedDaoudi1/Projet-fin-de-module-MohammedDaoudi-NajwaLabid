import streamlit as st
import pandas as pd
import joblib
import re

from pypdf import PdfReader

# Configuration
st.set_page_config(
    page_title="Agent Architecte Logiciel",
    page_icon="🏗️",
    layout="wide"
)

# Chargement du modèle
@st.cache_resource
def load_model():
    return joblib.load("models/fr_nfr_classifier.pkl")

model = load_model()

# Extraction PDF
def extract_pdf(file):
    reader = PdfReader(file)
    text = ""

    for page in reader.pages:
        content = page.extract_text()

        if content:
            text += content + "\n"

    return text

# Découpage des exigences
def extract_requirements(text):

    lines = text.split("\n")

    requirements = []

    for line in lines:

        line = line.strip()

        if len(line) > 20:
            requirements.append(line)

    return requirements


# Interface
st.title("🏗️ Agent Architecte Logiciel Intelligent")

st.markdown("""
### Analyse intelligente des cahiers des charges

Importez votre document pour identifier automatiquement
les exigences fonctionnelles et non fonctionnelles.
""")

st.divider()

# Importation
st.subheader("📄 1. Importer un cahier des charges")

uploaded_file = st.file_uploader(
    "Choisir un fichier PDF",
    type=["pdf"]
)

if uploaded_file:

    if st.button("🔍 Analyser le document"):

        with st.spinner("Analyse du cahier des charges..."):

            # Extraction
            text = extract_pdf(uploaded_file)

            # Extraction des exigences
            requirements = extract_requirements(text)

            if not requirements:
                st.error("Aucun texte exploitable trouvé.")
                st.stop()

            # Classification
            predictions = model.predict(requirements)

            probabilities = model.predict_proba(requirements)

            results = []

            for requirement, prediction, probability in zip(
                requirements,
                predictions,
                probabilities
            ):

                confidence = max(probability) * 100

                results.append({
                    "Exigence": requirement,
                    "Classification": prediction,
                    "Confiance (%)": round(confidence, 2)
                })

            df = pd.DataFrame(results)

            st.session_state["results"] = df

            st.success("Analyse terminée avec succès !")


# Affichage
if "results" in st.session_state:

    df = st.session_state["results"]

    st.divider()

    st.subheader("📊 2. Résultats de l'analyse")

    total = len(df)

    fr_count = len(df[df["Classification"] == "FR"])

    nfr_count = len(df[df["Classification"] == "NFR"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Total des exigences", total)

    col2.metric("Exigences fonctionnelles", fr_count)

    col3.metric("Exigences non fonctionnelles", nfr_count)

    st.divider()

    # Graphique
    st.subheader("📈 Répartition des exigences")

    chart_data = pd.DataFrame({
        "Type": ["FR", "NFR"],
        "Nombre": [fr_count, nfr_count]
    })

    st.bar_chart(
        chart_data.set_index("Type")
    )

    # Tableau
    st.subheader("📋 3. Détail des exigences")

    st.dataframe(
        df,
        use_container_width=True
    )

    # Filtrage
    st.subheader("🔎 Filtrer les exigences")

    selected_type = st.selectbox(
        "Choisir une catégorie",
        ["Toutes", "FR", "NFR"]
    )

    if selected_type != "Toutes":

        filtered_df = df[
            df["Classification"] == selected_type
        ]

    else:

        filtered_df = df

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # Export Excel
    st.download_button(
        label="📥 Télécharger les résultats Excel",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="analyse_exigences.csv",
        mime="text/csv"
    )