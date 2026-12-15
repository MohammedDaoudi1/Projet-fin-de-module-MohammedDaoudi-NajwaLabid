import pandas as pd
import requests
import streamlit as st
from frontend import api_client
from frontend.mermaid_component import render_mermaid

st.set_page_config(
    page_title="Agent Architecte Logiciel",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "🏠 Accueil",
    "📄 Importation du cahier des charges",
    "📊 Analyse des exigences",
    "🏛️ Comparaison des architectures",
    "📐 Diagrammes",
    "📑 Rapport",
    "🧠 Modèle IA (From Scratch)",
]

CRITERIA_LABELS = {
    "cout": "Coût",
    "performance": "Performance",
    "scalabilite": "Scalabilité",
    "securite": "Sécurité",
    "maintenabilite": "Maintenabilité",
    "complexite_developpement": "Complexité de développement",
    "disponibilite": "Disponibilité",
}

if "current_page" not in st.session_state:
    st.session_state["current_page"] = PAGES[0]
if "project_name" not in st.session_state:
    st.session_state["project_name"] = "Mon Projet Logiciel"
if "filename" not in st.session_state:
    st.session_state["filename"] = ""
if "extracted_text" not in st.session_state:
    st.session_state["extracted_text"] = ""
if "requirements" not in st.session_state:
    st.session_state["requirements"] = []
if "architecture_analysis" not in st.session_state:
    st.session_state["architecture_analysis"] = None
if "diagrams" not in st.session_state:
    st.session_state["diagrams"] = None


def go_to(page_name: str):
    st.session_state["current_page"] = page_name
    st.rerun()


def compute_stats(reqs: list[dict]) -> dict:
    total = len(reqs)
    fr_count = sum(1 for r in reqs if r.get("classification") == "FR")
    nfr_count = sum(1 for r in reqs if r.get("classification") == "NFR")
    return {
        "total": total,
        "fr_count": fr_count,
        "nfr_count": nfr_count,
        "fr_percentage": round((fr_count / total) * 100, 2) if total else 0.0,
        "nfr_percentage": round((nfr_count / total) * 100, 2) if total else 0.0,
    }


def _handle_api_error(exc: Exception):
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        try:
            detail = exc.response.json().get("detail", exc.response.text)
        except Exception:
            detail = exc.response.text
        st.error(f"Erreur API ({exc.response.status_code}) : {detail}")
    else:
        st.error(f"Impossible de contacter le backend FastAPI ({api_client.API_URL}) : {exc}")


# Sidebar navigation
with st.sidebar:
    st.title("🏗️ Agent Architecte")
    st.caption("Conception Avancée & Aide à la Décision")
    st.divider()

    selected = st.radio(
        "Navigation",
        PAGES,
        index=PAGES.index(st.session_state["current_page"]),
        label_visibility="collapsed",
    )
    if selected != st.session_state["current_page"]:
        st.session_state["current_page"] = selected
        st.rerun()

    st.divider()
    is_healthy, health_info = api_client.check_health()
    if is_healthy:
        status_txt = "Entraîné" if health_info.get("custom_ai_ready") else "Non entraîné"
        st.success(
            f"Backend FastAPI en ligne\n\n"
            f"Modèle IA : `{health_info.get('custom_ai_model', 'ArchTransformerNet-v1')}` ({status_txt})"
        )
    else:
        st.error("Backend FastAPI hors ligne")
        st.caption("Lancez `uvicorn backend.main:app --reload`")

    if st.session_state["requirements"]:
        stats = compute_stats(st.session_state["requirements"])
        st.info(f"Exigences chargées : **{stats['total']}** ({stats['fr_count']} FR / {stats['nfr_count']} NFR)")


page = st.session_state["current_page"]

# ---------------------------------------------------------------------------
# 1. ACCUEIL
# ---------------------------------------------------------------------------
if page == PAGES[0]:
    st.title("🏗️ Agent Architecte Logiciel – Conception Avancée")
    st.markdown(
        """
        Bienvenue dans votre assistant intelligent d'analyse de cahiers des charges et de conception architecturale.
        Cette application repose sur une architecture modulaire **100 % locale** :
        - **Classification automatique des exigences** (FR / NFR) par Machine Learning (`TF-IDF + Logistic Regression`).
        - **Comparaison objective des architectures** (Monolithique, Microservices, Serverless) via notre réseau neuronal **PyTorch entraîné from scratch (`ArchTransformerNet-v1`)**.
        - **Génération automatique de diagrammes Mermaid** (Architecture globale, Composants, Déploiement) à partir des sorties structurées du modèle.
        - **Export d'un rapport professionnel complet en PDF**.
        """
    )

    st.divider()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("### 1. Analyse ML")
        st.write("Importez un cahier des charges (PDF, DOCX, TXT), extrayez les exigences et corrigez la classification si besoin.")
    with col2:
        st.markdown("### 2. Décision Deep Learning")
        st.write("Notre Transformer PyTorch from scratch compare Monolithique, Microservices et Serverless sur 7 critères.")
    with col3:
        st.markdown("### 3. Livrables")
        st.write("Visualisez et exportez 3 diagrammes Mermaid (SVG/PNG) ainsi qu'un rapport d'architecture complet en PDF.")

    st.divider()
    if st.button("🚀 Commencer une analyse", type="primary", use_container_width=False):
        go_to(PAGES[1])


# ---------------------------------------------------------------------------
# 2. IMPORTATION DU CAHIER DES CHARGES
# ---------------------------------------------------------------------------
elif page == PAGES[1]:
    st.title("📄 Importation du cahier des charges")
    st.write("Importez votre document au format **PDF**, **DOCX** ou **TXT** pour en extraire le texte et identifier les exigences.")

    st.session_state["project_name"] = st.text_input(
        "Nom du projet",
        value=st.session_state["project_name"],
        placeholder="Ex: Plateforme E-Commerce B2B",
    )

    uploaded_file = st.file_uploader(
        "Choisir un fichier (PDF, DOCX, TXT)",
        type=["pdf", "docx", "txt"],
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        col_ext, col_ana = st.columns(2)

        with col_ext:
            if st.button("👁️ Extraire et prévisualiser le texte", use_container_width=True):
                with st.spinner("Extraction du texte via FastAPI..."):
                    try:
                        res = api_client.extract_document(file_bytes, uploaded_file.name)
                        st.session_state["filename"] = res["filename"]
                        st.session_state["extracted_text"] = res["extracted_text"]
                        st.success(f"Texte extrait ({res['candidate_count']} exigences candidates détectées).")
                    except Exception as exc:
                        _handle_api_error(exc)

        with col_ana:
            if st.button("🔍 Extraire et lancer l'analyse ML", type="primary", use_container_width=True):
                with st.spinner("Extraction et classification des exigences en cours..."):
                    try:
                        res = api_client.upload_and_analyze(file_bytes, uploaded_file.name)
                        st.session_state["filename"] = res["filename"]
                        st.session_state["extracted_text"] = res["extracted_text"]
                        st.session_state["requirements"] = res["requirements"]
                        st.session_state["architecture_analysis"] = None
                        st.session_state["diagrams"] = None
                        st.success(f"Analyse terminée : {res['statistics']['total']} exigences classifiées !")
                    except Exception as exc:
                        _handle_api_error(exc)

    if st.session_state["extracted_text"]:
        st.divider()
        st.subheader(f"Contenu extrait : {st.session_state['filename']}")
        st.text_area(
            "Texte brut extrait du document",
            value=st.session_state["extracted_text"],
            height=280,
            disabled=True,
        )
        if st.session_state["requirements"]:
            if st.button("➡️ Voir l'analyse des exigences", type="primary"):
                go_to(PAGES[2])


# ---------------------------------------------------------------------------
# 3. ANALYSE DES EXIGENCES
# ---------------------------------------------------------------------------
elif page == PAGES[2]:
    st.title("📊 Analyse des exigences (FR / NFR)")

    reqs = st.session_state["requirements"]
    if not reqs:
        st.warning("Aucune exigence analysée pour le moment. Veuillez d'abord importer un cahier des charges.")
        if st.button("📄 Aller à l'importation"):
            go_to(PAGES[1])
        st.stop()

    stats = compute_stats(reqs)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total des exigences", stats["total"])
    c2.metric("Exigences Fonctionnelles (FR)", f"{stats['fr_count']} ({stats['fr_percentage']}%)")
    c3.metric("Exigences Non Fonctionnelles (NFR)", f"{stats['nfr_count']} ({stats['nfr_percentage']}%)")
    avg_conf = round(sum(r.get("confidence", 0) for r in reqs) / len(reqs), 2) if reqs else 0.0
    c4.metric("Confiance moyenne", f"{avg_conf}%")

    st.divider()
    col_chart, col_pct = st.columns([2, 1])
    with col_chart:
        st.subheader("📈 Répartition FR / NFR")
        chart_df = pd.DataFrame({
            "Catégorie": ["FR (Fonctionnelles)", "NFR (Non Fonctionnelles)"],
            "Nombre": [stats["fr_count"], stats["nfr_count"]],
        }).set_index("Catégorie")
        st.bar_chart(chart_df)
    with col_pct:
        st.subheader("📌 Synthèse")
        st.dataframe(
            pd.DataFrame([
                {"Type": "FR", "Nombre": stats["fr_count"], "Pourcentage (%)": stats["fr_percentage"]},
                {"Type": "NFR", "Nombre": stats["nfr_count"], "Pourcentage (%)": stats["nfr_percentage"]},
            ]),
            use_container_width=True,
            hide_index=True,
        )

    st.divider()
    st.subheader("✏️ Tableau des exigences (correction manuelle possible)")
    st.caption("Vous pouvez modifier la colonne **Classification** (FR ou NFR) directement dans le tableau, puis cliquer sur Enregistrer.")

    filter_choice = st.selectbox("Filtrer par catégorie", ["Toutes", "FR", "NFR"])
    df_all = pd.DataFrame(reqs)
    if filter_choice != "Toutes":
        df_view = df_all[df_all["classification"] == filter_choice].copy()
    else:
        df_view = df_all.copy()

    edited_df = st.data_editor(
        df_view,
        column_config={
            "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
            "requirement": st.column_config.TextColumn("Exigence", disabled=True, width="large"),
            "classification": st.column_config.SelectboxColumn(
                "Classification",
                options=["FR", "NFR"],
                required=True,
                width="small",
            ),
            "confidence": st.column_config.NumberColumn("Confiance (%)", disabled=True, format="%.2f %%", width="small"),
        },
        use_container_width=True,
        hide_index=True,
        key="requirements_editor",
    )

    col_save, col_csv, col_next = st.columns([1, 1, 1])
    with col_save:
        if st.button("💾 Appliquer les corrections", use_container_width=True):
            updated_map = {int(row["id"]): row["classification"] for _, row in edited_df.iterrows()}
            for item in st.session_state["requirements"]:
                if item["id"] in updated_map:
                    item["classification"] = updated_map[item["id"]]
            st.success("Classifications mises à jour !")
            st.rerun()

    with col_csv:
        csv_bytes = pd.DataFrame(st.session_state["requirements"]).to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 Exporter en CSV",
            data=csv_bytes,
            file_name="analyse_exigences.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col_next:
        if st.button("➡️ Comparer les architectures", type="primary", use_container_width=True):
            go_to(PAGES[3])


# ---------------------------------------------------------------------------
# 4. COMPARAISON DES ARCHITECTURES
# ---------------------------------------------------------------------------
elif page == PAGES[3]:
    st.title("🏛️ Comparaison des architectures logicielles")

    reqs = st.session_state["requirements"]
    if not reqs:
        st.warning("Veuillez d'abord analyser un cahier des charges.")
        if st.button("📄 Aller à l'importation"):
            go_to(PAGES[1])
        st.stop()

    fr_list = [r["requirement"] for r in reqs if r.get("classification") == "FR"]
    nfr_list = [r["requirement"] for r in reqs if r.get("classification") == "NFR"]

    st.info(f"Analyse basée sur **{len(fr_list)}** exigences fonctionnelles (FR) et **{len(nfr_list)}** exigences non fonctionnelles (NFR).")

    if st.button("🧠 Lancer la comparaison (Modèle IA PyTorch)", type="primary"):
        with st.spinner("Inférence du réseau neuronal ArchTransformerNet en cours..."):
            try:
                res = api_client.compare_architectures(fr_list, nfr_list)
                st.session_state["architecture_analysis"] = res["architecture_analysis"]
                st.session_state["diagrams"] = None
                st.success("Comparaison générée avec succès !")
            except Exception as exc:
                _handle_api_error(exc)

    analysis = st.session_state["architecture_analysis"]
    if analysis:
        rec = analysis.get("recommended_architecture", {})
        st.divider()
        st.subheader(f"🏆 Architecture recommandée : {rec.get('name', 'Non définie')}")
        st.success(rec.get("justification", ""))

        techs = rec.get("technologies", [])
        if techs:
            st.markdown("**Technologies recommandées :** " + ", ".join(f"`{t}`" for t in techs))
        if rec.get("conditions_changement"):
            st.caption(f"**Conditions pouvant modifier ce choix :** {rec['conditions_changement']}")

        st.divider()
        st.subheader("📊 Tableau comparatif des notes (sur 5)")
        archs = analysis.get("architectures", [])
        if archs:
            table_rows = []
            for key, label in CRITERIA_LABELS.items():
                row = {"Critère": label}
                for arch in archs:
                    row[arch["name"]] = arch.get("scores", {}).get(key, 0)
                table_rows.append(row)
            score_df = pd.DataFrame(table_rows)
            st.dataframe(score_df, use_container_width=True, hide_index=True)

            st.bar_chart(score_df.set_index("Critère"))

            st.subheader("🔍 Détail par architecture")
            tabs = st.tabs([a["name"] for a in archs])
            for tab, arch in zip(tabs, archs):
                with tab:
                    st.write(arch.get("description", ""))
                    c_av, c_inc, c_risk = st.columns(3)
                    with c_av:
                        st.markdown("**✅ Avantages**")
                        for item in arch.get("avantages", []):
                            st.markdown(f"- {item}")
                    with c_inc:
                        st.markdown("**⚠️ Inconvénients**")
                        for item in arch.get("inconvenients", []):
                            st.markdown(f"- {item}")
                    with c_risk:
                        st.markdown("**🚨 Risques**")
                        for item in arch.get("risques", []):
                            st.markdown(f"- {item}")
                    st.markdown(f"**Justification :** {arch.get('justification', '')}")

        hypotheses = analysis.get("hypotheses", [])
        missing = analysis.get("informations_manquantes", [])
        if hypotheses or missing:
            st.divider()
            c_hyp, c_miss = st.columns(2)
            with c_hyp:
                st.subheader("💡 Hypothèses formulées")
                if hypotheses:
                    for h in hypotheses:
                        st.markdown(f"- {h}")
                else:
                    st.write("Aucune hypothèse particulière.")
            with c_miss:
                st.subheader("❓ Informations manquantes")
                if missing:
                    for m in missing:
                        st.markdown(f"- {m}")
                else:
                    st.write("Aucune information manquante signalée.")

        st.divider()
        if st.button("➡️ Générer les diagrammes Mermaid", type="primary"):
            go_to(PAGES[4])


# ---------------------------------------------------------------------------
# 5. DIAGRAMMES
# ---------------------------------------------------------------------------
elif page == PAGES[4]:
    st.title("📐 Génération automatique des diagrammes")

    analysis = st.session_state["architecture_analysis"]
    reqs = st.session_state["requirements"]
    if not analysis:
        st.warning("Veuillez d'abord effectuer la comparaison des architectures.")
        if st.button("🏛️ Aller à la comparaison"):
            go_to(PAGES[3])
        st.stop()

    fr_list = [r["requirement"] for r in reqs if r.get("classification") == "FR"]
    nfr_list = [r["requirement"] for r in reqs if r.get("classification") == "NFR"]

    if st.button("🎨 Générer les 3 diagrammes Mermaid", type="primary"):
        with st.spinner("Génération des diagrammes d'architecture globale, composants et déploiement..."):
            try:
                res = api_client.generate_diagrams(fr_list, nfr_list, analysis)
                st.session_state["diagrams"] = res["diagrams"]
                st.success("Diagrammes générés avec succès !")
            except Exception as exc:
                _handle_api_error(exc)

    diagrams = st.session_state["diagrams"]
    if diagrams:
        diagram_options = {
            "🌐 Architecture globale": ("global_architecture", "Diagramme d'architecture globale", "architecture_globale.mmd"),
            "🧩 Diagramme de composants": ("component_diagram", "Diagramme de composants", "diagramme_composants.mmd"),
            "☁️ Diagramme de déploiement": ("deployment_diagram", "Diagramme de déploiement", "diagramme_deploiement.mmd"),
        }
        selected_diag = st.radio(
            "Choisir le diagramme à afficher",
            list(diagram_options.keys()),
            horizontal=True,
        )
        key, title, mmd_filename = diagram_options[selected_diag]
        code = diagrams.get(key, "")
        if code:
            render_mermaid(code, key, title)
            col_dl, col_code = st.columns([1, 3])
            with col_dl:
                st.download_button(
                    "📥 Télécharger (.mmd)",
                    data=code.encode("utf-8"),
                    file_name=mmd_filename,
                    mime="text/plain",
                    key=f"dl_{key}",
                )
            with col_code:
                with st.expander("Voir le code Mermaid"):
                    st.code(code, language="mermaid")
        else:
            st.warning("Diagramme non disponible.")

        st.divider()
        if st.button("➡️ Prévisualiser et exporter le rapport PDF", type="primary"):
            go_to(PAGES[5])


# ---------------------------------------------------------------------------
# 6. RAPPORT
# ---------------------------------------------------------------------------
elif page == PAGES[5]:
    st.title("📑 Rapport final d'architecture")

    reqs = st.session_state["requirements"]
    analysis = st.session_state["architecture_analysis"]
    diagrams = st.session_state["diagrams"]

    if not reqs:
        st.warning("Aucune donnée disponible. Veuillez d'abord analyser un cahier des charges.")
        st.stop()

    stats = compute_stats(reqs)
    fr_list = [r["requirement"] for r in reqs if r.get("classification") == "FR"]
    nfr_list = [r["requirement"] for r in reqs if r.get("classification") == "NFR"]

    report_payload = {
        "project_name": st.session_state["project_name"],
        "filename": st.session_state["filename"] or "Cahier des charges",
        "extracted_text": st.session_state["extracted_text"],
        "requirements": reqs,
        "statistics": stats,
        "architecture_analysis": analysis or {},
        "diagrams": diagrams or {},
    }

    col_btn, _ = st.columns([1, 2])
    with col_btn:
        if st.button("📄 Générer le PDF", type="primary", use_container_width=True):
            with st.spinner("Génération du rapport PDF via FastAPI..."):
                try:
                    pdf_bytes = api_client.generate_pdf_report(report_payload)
                    st.session_state["pdf_bytes"] = pdf_bytes
                    st.success("Rapport PDF prêt au téléchargement !")
                except Exception as exc:
                    _handle_api_error(exc)

    if st.session_state.get("pdf_bytes"):
        st.download_button(
            label="⬇️ Télécharger le rapport PDF",
            data=st.session_state["pdf_bytes"],
            file_name="rapport_architecture.pdf",
            mime="application/pdf",
            type="primary",
        )

    st.divider()
    st.subheader("👁️ Prévisualisation du rapport")

    with st.container(border=True):
        st.markdown(f"## {st.session_state['project_name']}")
        st.caption(f"Document source : {st.session_state['filename'] or 'Non précisé'}")

        st.markdown("### 1. Présentation du projet")
        st.write(
            "Rapport généré par l'Agent Architecte Logiciel combinant un classificateur ML (TF-IDF + Logistic Regression) "
            "et notre modèle neuronal PyTorch entraîné from scratch (ArchTransformerNet-v1)."
        )

        st.markdown("### 2. Résumé du cahier des charges")
        if analysis and analysis.get("project_summary"):
            st.write(analysis["project_summary"])
        else:
            st.write(st.session_state["extracted_text"][:600] + ("..." if len(st.session_state["extracted_text"]) > 600 else ""))

        st.markdown(f"### 3. Exigences fonctionnelles ({len(fr_list)})")
        for item in fr_list:
            st.markdown(f"- {item}")

        st.markdown(f"### 4. Exigences non fonctionnelles ({len(nfr_list)})")
        for item in nfr_list:
            st.markdown(f"- {item}")

        st.markdown("### 5. Statistiques de classification")
        st.write(
            f"- **Total** : {stats['total']}\n"
            f"- **FR** : {stats['fr_count']} ({stats['fr_percentage']}%)\n"
            f"- **NFR** : {stats['nfr_count']} ({stats['nfr_percentage']}%)"
        )

        st.markdown("### 6 & 7. Comparaison et architecture recommandée")
        if analysis:
            rec = analysis.get("recommended_architecture", {})
            st.markdown(f"**Architecture recommandée :** {rec.get('name', 'Non définie')}")
            st.write(rec.get("justification", ""))
        else:
            st.info("Comparaison non encore exécutée.")

        st.markdown("### 8. Diagrammes générés")
        if diagrams:
            for key, label in [
                ("global_architecture", "Architecture globale"),
                ("component_diagram", "Composants"),
                ("deployment_diagram", "Déploiement"),
            ]:
                if diagrams.get(key):
                    st.markdown(f"**{label}**")
                    st.code(diagrams[key], language="mermaid")
        else:
            st.info("Diagrammes non encore générés.")

        st.markdown("### 9. Conclusion")
        rec_name = (analysis or {}).get("recommended_architecture", {}).get("name", "adaptée")
        st.write(
            f"L'analyse des {stats['total']} exigences conduit à recommander une architecture **{rec_name}**, "
            "sous réserve de validation des hypothèses et informations manquantes identifiées."
        )


# ---------------------------------------------------------------------------
# 7. MODÈLE IA (FROM SCRATCH)
# ---------------------------------------------------------------------------
elif page == PAGES[6]:
    st.title("🧠 Notre Modèle IA Développé From Scratch")
    st.caption("Modèle neuronal PyTorch initialisé aléatoirement et entraîné sur notre corpus d'architecture logicielle.")

    try:
        info = api_client.get_model_info()
    except Exception as exc:
        _handle_api_error(exc)
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Modèle", info.get("model_name", "ArchTransformerNet-v1"))
    c2.metric("État", "Entraîné ✅" if info.get("is_trained") else "Non entraîné ❌")
    c3.metric("Paramètres", f"{info.get('total_parameters', 0):,}")
    c4.metric("Vocabulaire", f"{info.get('vocab_size', 0)} tokens")

    st.markdown(f"**Architecture :** `{info.get('architecture_type', '')}` | **Device :** `{info.get('device', 'cpu')}`")

    hp = info.get("hyperparameters", {})
    if hp:
        with st.expander("⚙️ Hyperparamètres du réseau neuronal"):
            st.json(hp)

    ds = info.get("dataset", {})
    if ds:
        st.divider()
        st.subheader("📚 Informations sur le Dataset")
        d1, d2, d3, d4 = st.columns(4)
        splits = ds.get("splits", {})
        d1.metric("Total exemples", ds.get("total_samples", 0))
        d2.metric("Train", splits.get("train", 0))
        d3.metric("Validation", splits.get("validation", 0))
        d4.metric("Test", splits.get("test", 0))
        st.caption(
            f"Provenance : {ds.get('curated_base_samples', 0)} exemples de base curés + "
            f"{ds.get('synthetic_augmented_samples', 0)} variations synthétiques contrôlées."
        )

    training = info.get("training", {})
    history = training.get("history", [])
    if history:
        st.divider()
        st.subheader("📈 Courbes d'apprentissage (Entraînement vs Validation)")
        hist_df = pd.DataFrame(history).set_index("epoch")
        col_l, col_a = st.columns(2)
        with col_l:
            st.markdown("**Loss (Entraînement vs Validation)**")
            st.line_chart(hist_df[["train_loss", "val_loss"]])
        with col_a:
            st.markdown("**Accuracy Architecture (Train vs Validation)**")
            st.line_chart(hist_df[["train_accuracy", "val_accuracy"]])
        st.caption(
            f"Meilleure époque : {training.get('best_epoch')} | "
            f"Meilleure val_loss : {training.get('best_val_loss')} | "
            f"Durée : {training.get('training_time_seconds')} s"
        )

    evaluation = info.get("evaluation", {})
    if evaluation:
        st.divider()
        st.subheader("🎯 Performances expérimentales sur le jeu de test")
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Accuracy Architecture", f"{round(evaluation.get('architecture_accuracy', 0) * 100, 2)} %")
        e2.metric("MAE Scores (1-5)", evaluation.get("score_mae", "-"))
        e3.metric("F1 Composants", evaluation.get("component_micro_f1", "-"))
        e4.metric("F1 Risques", evaluation.get("risk_micro_f1", "-"))

        cm = evaluation.get("confusion_matrix")
        if cm:
            st.markdown("**Matrice de confusion (Test Set)**")
            cm_df = pd.DataFrame(
                cm,
                index=["Réel: Monolithique", "Réel: Microservices", "Réel: Serverless"],
                columns=["Prédit: Monolithique", "Prédit: Microservices", "Prédit: Serverless"],
            )
            st.dataframe(cm_df, use_container_width=True)

    st.divider()
    if st.button("🔄 Réentraîner le modèle from scratch", type="primary"):
        with st.spinner("Réentraînement de ArchTransformerNet et évaluation sur le jeu de test..."):
            try:
                res = api_client.retrain_model()
                st.success(
                    f"Modèle réentraîné avec succès ! Accuracy test : "
                    f"{round(res['evaluation']['architecture_accuracy'] * 100, 2)} %"
                )
                st.rerun()
            except Exception as exc:
                _handle_api_error(exc)
