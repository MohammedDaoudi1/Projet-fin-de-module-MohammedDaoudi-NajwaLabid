
import os
import html
import requests
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

from frontend.report_component import render_report_download
from frontend.diagrams_page import render_diagrams_page


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

st.set_page_config(
    page_title="ISA Agent | Software Architecture",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# STYLE GLOBAL
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f7fc;
}

/* Conteneur principal */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #1e293b 100%);
}

section[data-testid="stSidebar"] * {
    color: #f8fafc;
}

section[data-testid="stSidebar"] .stRadio label {
    color: #e2e8f0;
}

/* Hero */

.hero {
    background: linear-gradient(120deg, #172554, #312e81, #4338ca);
    padding: 35px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 12px 30px rgba(49, 46, 129, 0.18);
}

.hero h1 {
    color: white;
    font-size: 2.2rem;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero p {
    color: #dbeafe;
    font-size: 1rem;
    margin-bottom: 0;
}

/* Cards */

.isa-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 5px 18px rgba(15, 23, 42, 0.04);
    height: 100%;
    transition: all 0.25s ease;
}

.isa-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 25px rgba(15, 23, 42, 0.08);
}

.isa-card-label {
    color: #6366f1;
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.isa-card h3 {
    color: #1e1b4b;
    font-size: 1.2rem;
    margin-top: 12px;
}

.isa-card p {
    color: #64748b;
    line-height: 1.6;
}

/* Pipeline */

.pipeline-step {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 12px 0;
    border-bottom: 1px solid #eef2ff;
}

.pipeline-step:last-child {
    border-bottom: none;
}

.pipeline-number {
    min-width: 34px;
    height: 34px;
    border-radius: 10px;
    background: #eef2ff;
    color: #4338ca;
    display: flex;
    justify-content: center;
    align-items: center;
    font-weight: 800;
}

.pipeline-text {
    color: #334155;
    font-weight: 600;
    font-size: 0.9rem;
}

/* Section headings */

.section-heading {
    color: #1e293b;
    font-size: 1.45rem;
    font-weight: 800;
    margin-top: 20px;
    margin-bottom: 8px;
}

.section-description {
    color: #64748b;
    margin-bottom: 20px;
}

/* Recommendation */

.recommendation-card {
    background: linear-gradient(120deg, #eef2ff, #f5f3ff);
    border: 1px solid #c7d2fe;
    border-left: 5px solid #4f46e5;
    padding: 25px;
    border-radius: 16px;
}

.recommendation-card h3 {
    color: #312e81;
    margin-bottom: 10px;
}

.recommendation-card p {
    color: #475569;
    line-height: 1.6;
}

/* Footer */

.footer {
    text-align: center;
    color: #94a3b8;
    font-size: 0.8rem;
    padding: 25px 0 5px 0;
}

/* Upload */

[data-testid="stFileUploader"] {
    background: white;
    padding: 15px;
    border: 1px dashed #a5b4fc;
    border-radius: 15px;
}

/* Buttons */

.stButton > button {
    border-radius: 10px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def safe_text(value):
    """Échappe les caractères HTML des données dynamiques."""
    return html.escape(str(value if value is not None else ""))


def check_api():
    """Vérifie la disponibilité du backend."""
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )
        return response.status_code == 200

    except requests.RequestException:
        return False


def analyze_file(uploaded_file):
    """Envoie le document au backend pour analyse."""

    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/octet-stream"
            )
        }

        response = requests.post(
            f"{API_URL}/api/v1/documents/analyze",
            files=files,
            timeout=180
        )

        if response.status_code != 200:
            try:
                detail = response.json().get(
                    "detail",
                    "Erreur inconnue"
                )
            except ValueError:
                detail = response.text

            return None, detail

        return response.json(), None

    except requests.Timeout:
        return None, "Le serveur a dépassé le délai de réponse."

    except requests.RequestException as error:
        return None, f"Impossible de contacter le backend : {error}"


def flatten_requirements(requirements):
    """Transforme les exigences en DataFrame."""

    rows = []

    for item in requirements:
        confidence = item.get("confidence", 0)

        rows.append({
            "Exigence": item.get("requirement", ""),
            "Classification": item.get("classification", "Inconnue"),
            "Confiance": f"{confidence * 100:.2f} %",
            "Ambiguïtés": len(item.get("ambiguities", []))
        })

    return pd.DataFrame(rows)


def render_mermaid(diagram):
    """Affiche un diagramme Mermaid."""

    if not diagram:
        st.warning("Aucun diagramme architectural disponible.")
        return

    safe_diagram = (
        str(diagram)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    mermaid_html = f"""
    <div style="
        width:100%;
        overflow:auto;
        background:white;
        padding:20px;
        border-radius:15px;
    ">
        <pre class="mermaid">
{safe_diagram}
        </pre>
    </div>

    <script type="module">
        import mermaid from
        'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';

        mermaid.initialize({{
            startOnLoad: true,
            theme: 'default',
            securityLevel: 'strict'
        }});
    </script>
    """

    components.html(
        mermaid_html,
        height=550,
        scrolling=True
    )


def render_hero(title, description):
    """Affiche une bannière de page."""

    st.markdown(
        f"""
        <div class="hero">
            <h1>{safe_text(title)}</h1>
            <p>{safe_text(description)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )



def render_pipeline_card():
    """Affiche le pipeline avec les composants natifs Streamlit."""

    with st.container(border=True):

        st.caption("PIPELINE D'ANALYSE")

        st.subheader("De la spécification à la conception")

        st.write(
            "Le système transforme un cahier des charges "
            "en exigences structurées et en propositions "
            "architecturales."
        )

        st.divider()

        steps = [
            ("01", "Importation du document", "PDF ou DOCX"),
            ("02", "Extraction du texte", "Récupération des exigences"),
            ("03", "Classification", "Exigences FR et NFR"),
            ("04", "Détection des ambiguïtés", "Identification des termes imprécis"),
            ("05", "Évaluation architecturale", "Comparaison des styles"),
            ("06", "Recommandation finale", "Architecture et diagramme")
        ]

        for number, title, description in steps:

            col1, col2 = st.columns([0.15, 0.85])

            with col1:
                st.markdown(f"### {number}")

            with col2:
                st.markdown(f"**{title}**")
                st.caption(description)

            st.divider()



# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding:10px 0 20px 0;">
            <div style="font-size:2rem;">🏗️</div>
            <h2 style="margin:0;color:white;">ISA Agent</h2>
            <p style="color:#cbd5e1;font-size:0.8rem;">
                Intelligent Software Architect Agent
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Sélectionner une page",
        [
            "Analyse documentaire",
            "Diagrammes UML",
            "Rapport PDF",
            "À propos du projet"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### État du système")

    if check_api():
        st.success("Backend connecté")
    else:
        st.error("Backend indisponible")

    st.caption(f"API : {API_URL}")

    st.divider()

    st.caption("ISA Agent — Assistant de conception logicielle")


# ============================================================
# RÉCUPÉRATION DU RÉSULTAT
# ============================================================

result = st.session_state.get("analysis_result")


# ============================================================
# PAGE 1 : ANALYSE DOCUMENTAIRE
# ============================================================

if page == "Analyse documentaire":

    render_hero(
        "Intelligent Software Architect Agent",
        "Analyse intelligente des exigences et recommandation "
        "automatique d'architectures logicielles."
    )

    # Introduction et pipeline

    left, right = st.columns([1.15, 0.85], gap="large")

    with left:

        st.markdown(
            '<div class="section-heading">Analysez votre cahier des charges</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <p class="section-description">
                Importez votre document de spécifications pour
                identifier les exigences, détecter les ambiguïtés
                et obtenir une proposition d'architecture logicielle.
            </p>
            """,
            unsafe_allow_html=True
        )

        uploaded_file = st.file_uploader(
            "Déposer un document",
            type=["pdf", "docx"],
            help="Formats acceptés : PDF et Word."
        )

        analyze_button = st.button(
            "🚀 Lancer l'analyse",
            type="primary",
            use_container_width=True,
            disabled=uploaded_file is None
        )

        if analyze_button and uploaded_file is not None:

            with st.spinner(
                "Analyse en cours : extraction, classification "
                "et recommandation architecturale..."
            ):

                new_result, error = analyze_file(uploaded_file)

            if error:
                st.error(error)

            else:
                st.session_state["analysis_result"] = new_result
                st.session_state["analysis_filename"] = uploaded_file.name

                st.success("Analyse terminée avec succès !")

                st.rerun()

    with right:
        render_pipeline_card()

    # Actualisation du résultat après une éventuelle analyse

    result = st.session_state.get("analysis_result")

    if result:

        st.divider()

        document = result.get("document", {})
        requirements = result.get("requirements", [])
        recommendation = result.get("recommendation", {})
        ranking_data = result.get("ranking", [])

        # ----------------------------------------------------
        # VUE D'ENSEMBLE
        # ----------------------------------------------------

        st.markdown(
            '<div class="section-heading">📊 Vue d’ensemble</div>',
            unsafe_allow_html=True
        )

        total = len(requirements)

        fr_count = sum(
            1 for item in requirements
            if item.get("classification") == "FR"
        )

        nfr_count = sum(
            1 for item in requirements
            if item.get("classification") == "NFR"
        )

        ambiguity_count = result.get("ambiguity_count", 0)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Exigences détectées", total)
        col2.metric("Fonctionnelles", fr_count)
        col3.metric("Non fonctionnelles", nfr_count)
        col4.metric("Ambiguïtés", ambiguity_count)

        st.caption(
            f"Document : {document.get('filename', 'Non renseigné')} | "
            f"{document.get('word_count', 0)} mots | "
            f"{document.get('text_length', 0)} caractères"
        )

        # ----------------------------------------------------
        # RECOMMANDATION
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-heading">🏆 Architecture recommandée</div>',
            unsafe_allow_html=True
        )

        recommendation_name = safe_text(
            recommendation.get("name", "Architecture non renseignée")
        )

        recommendation_description = safe_text(
            recommendation.get("description", "")
        )

        recommendation_percentage = recommendation.get("percentage", 0)

        st.markdown(
            f"""
            <div class="recommendation-card">

                <div class="isa-card-label">
                    MEILLEURE PROPOSITION
                </div>

                <h3>{recommendation_name}</h3>

                <p>{recommendation_description}</p>

                <strong>
                    Score relatif :
                    {recommendation_percentage:.2f} %
                </strong>

            </div>
            """,
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### ✅ Avantages")

            for advantage in recommendation.get("advantages", []):
                st.markdown(f"- {advantage}")

        with col2:

            st.markdown("#### ⚠️ Limitations")

            for limitation in recommendation.get("limitations", []):
                st.markdown(f"- {limitation}")

        st.markdown("#### 🧩 Composants proposés")

        for component in recommendation.get("components", []):
            st.markdown(f"- {component}")

        # ----------------------------------------------------
        # CLASSIFICATION
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-heading">🧠 Classification des exigences</div>',
            unsafe_allow_html=True
        )

        dataframe = flatten_requirements(requirements)

        if not dataframe.empty:

            st.dataframe(
                dataframe,
                use_container_width=True,
                hide_index=True
            )

        fr_tab, nfr_tab = st.tabs([
            f"Fonctionnelles ({fr_count})",
            f"Non fonctionnelles ({nfr_count})"
        ])

        with fr_tab:

            for index, item in enumerate(requirements, start=1):

                if item.get("classification") == "FR":

                    with st.container(border=True):

                        st.markdown(
                            f"**Exigence {index}** — "
                            f"{item.get('requirement', '')}"
                        )

                        st.caption(
                            f"Confiance : "
                            f"{item.get('confidence', 0) * 100:.2f} %"
                        )

        with nfr_tab:

            for index, item in enumerate(requirements, start=1):

                if item.get("classification") == "NFR":

                    with st.container(border=True):

                        st.markdown(
                            f"**Exigence {index}** — "
                            f"{item.get('requirement', '')}"
                        )

                        st.caption(
                            f"Confiance : "
                            f"{item.get('confidence', 0) * 100:.2f} %"
                        )

        # ----------------------------------------------------
        # AMBIGUITÉS
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-heading">⚠️ Détection des ambiguïtés</div>',
            unsafe_allow_html=True
        )

        ambiguity_found = False

        for index, item in enumerate(requirements, start=1):

            for ambiguity in item.get("ambiguities", []):

                ambiguity_found = True

                with st.expander(
                    f"Exigence {index} — "
                    f"Terme : {ambiguity.get('term', 'Non renseigné')}"
                ):

                    st.write(item.get("requirement", ""))

                    st.warning(
                        ambiguity.get("problem", "Problème non renseigné")
                    )

                    st.info(
                        "Suggestion : "
                        + ambiguity.get("suggestion", "Aucune suggestion")
                    )

        if not ambiguity_found:

            st.success(
                "Aucune expression ambiguë connue n'a été détectée."
            )

        # ----------------------------------------------------
        # COMPARAISON DES ARCHITECTURES
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-heading">📈 Comparaison des architectures</div>',
            unsafe_allow_html=True
        )

        if ranking_data:

            ranking = pd.DataFrame(ranking_data)

            rename_columns = {
                "name": "Architecture",
                "score": "Score",
                "percentage": "Pourcentage",
                "description": "Description"
            }

            ranking = ranking.rename(columns=rename_columns)

            expected_columns = [
                "Architecture",
                "Score",
                "Pourcentage",
                "Description"
            ]

            available_columns = [
                column for column in expected_columns
                if column in ranking.columns
            ]

            st.dataframe(
                ranking[available_columns],
                use_container_width=True,
                hide_index=True
            )

            if "Architecture" in ranking.columns and "Pourcentage" in ranking.columns:

                chart_data = ranking.set_index(
                    "Architecture"
                )["Pourcentage"]

                st.markdown("#### Scores des architectures")

                st.bar_chart(chart_data)

        else:

            st.info("Aucune comparaison architecturale disponible.")

        # ----------------------------------------------------
        # DIAGRAMME ARCHITECTURAL
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-heading">🏗️ Diagramme architectural</div>',
            unsafe_allow_html=True
        )

        render_mermaid(result.get("diagram", ""))

        with st.expander("Afficher le code Mermaid"):

            st.code(
                result.get("diagram", ""),
                language="mermaid"
            )

        # ----------------------------------------------------
        # TEXTE EXTRAIT
        # ----------------------------------------------------

        st.divider()

        with st.expander("📄 Consulter le texte extrait du document"):

            st.text_area(
                "Texte extrait",
                value=result.get("extracted_text", ""),
                height=300,
                disabled=True
            )

        st.success(
            "L'analyse a été réalisée par le classificateur FR/NFR "
            "et le moteur personnalisé de décision architecturale."
        )

    else:

        st.info(
            "Importez un document PDF ou DOCX pour commencer "
            "l'analyse. Les résultats apparaîtront ici."
        )


# ============================================================
# PAGE 2 : DIAGRAMMES UML
# ============================================================

elif page == "Diagrammes UML":

    render_hero(
        "Diagrammes UML",
        "Visualisez les différentes représentations de votre système."
    )

    result = st.session_state.get("analysis_result")

    if result:

        render_diagrams_page(result)

    else:

        st.warning(
            "Vous devez d'abord analyser un cahier des charges "
            "dans la page Analyse documentaire."
        )

        if st.button("Aller à l'analyse documentaire"):
            st.session_state["analysis_result"] = None
            st.rerun()


# ============================================================
# PAGE 3 : RAPPORT PDF
# ============================================================

elif page == "Rapport PDF":

    render_hero(
        "Rapport d'analyse",
        "Consultez et téléchargez le rapport généré à partir "
        "de l'analyse de votre cahier des charges."
    )

    result = st.session_state.get("analysis_result")

    if result:

        st.markdown("### 📑 Génération du rapport")

        st.write(
            "Le rapport regroupe les résultats de l'analyse, "
            "les exigences détectées et la recommandation architecturale."
        )

        render_report_download(result, API_URL)

    else:

        st.warning(
            "Aucun résultat disponible. Analysez d'abord un document."
        )


# ============================================================
# PAGE 4 : À PROPOS
# ============================================================

elif page == "À propos du projet":

    render_hero(
        "À propos de ISA Agent",
        "Un assistant intelligent pour accompagner "
        "la conception des architectures logicielles."
    )

    st.markdown("### 🎯 Objectif du projet")

    st.write(
        """
        Intelligent Software Architect Agent est une application
        destinée à assister les ingénieurs logiciels dans l'analyse
        des cahiers des charges et la prise de décisions architecturales.

        À partir d'un document de spécifications, l'application extrait
        les exigences, les classe, détecte les ambiguïtés et compare
        plusieurs styles architecturaux.
        """
    )

    st.divider()

    st.markdown("### ⚙️ Fonctionnalités principales")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        - 📄 Extraction des documents PDF et DOCX.
        - 🧠 Classification FR / NFR.
        - ⚠️ Détection des ambiguïtés.
        - 📊 Évaluation des architectures.
        """)

    with col2:

        st.markdown("""
        - 🏆 Recommandation architecturale.
        - 🏗️ Génération de diagrammes.
        - 📑 Génération de rapports PDF.
        - 🔌 API backend avec FastAPI.
        """)

    st.divider()

    st.markdown("### 🛠️ Technologies utilisées")

    technologies = pd.DataFrame([
        {"Composant": "Backend", "Technologie": "Python / FastAPI"},
        {"Composant": "Frontend", "Technologie": "Streamlit"},
        {"Composant": "Classification", "Technologie": "TF-IDF / Logistic Regression"},
        {"Composant": "Traitement des données", "Technologie": "Pandas"},
        {"Composant": "Documents", "Technologie": "PDF / DOCX"},
        {"Composant": "Diagrammes", "Technologie": "Mermaid"}
    ])

    st.dataframe(
        technologies,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### 🧩 Architecture du moteur intelligent")

    st.write(
        """
        Le projet utilise deux composants complémentaires :

        1. Un classificateur Machine Learning chargé de distinguer
           les exigences fonctionnelles et non fonctionnelles.

        2. Un moteur de décision architectural personnalisé,
           fondé sur des règles et des critères de sélection.

        Le moteur architectural n'est pas un modèle de langage
        entraîné depuis zéro et ne dépend pas d'Ollama.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        Intelligent Software Architect Agent ·
        Analyse intelligente et conception logicielle
    </div>
    """,
    unsafe_allow_html=True
)
