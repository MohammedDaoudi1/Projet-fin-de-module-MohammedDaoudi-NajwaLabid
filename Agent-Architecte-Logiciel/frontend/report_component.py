
import requests
import streamlit as st


def render_report_download(result, api_url):
    """Génère le rapport PDF et affiche son bouton de téléchargement."""

    st.markdown("## 📑 Rapport d'analyse")

    if st.button(
        "Générer le rapport PDF",
        type="primary",
        key="generate_pdf_report"
    ):
        with st.spinner("Génération du rapport PDF..."):

            try:
                response = requests.post(
                    f"{api_url}/api/v1/reports/generate",
                    json={"analysis": result},
                    timeout=120
                )

                if response.status_code != 200:
                    try:
                        message = response.json().get(
                            "detail",
                            "Erreur inconnue"
                        )
                    except ValueError:
                        message = response.text

                    st.error(
                        f"Impossible de générer le rapport : {message}"
                    )

                elif not response.content.startswith(b"%PDF"):
                    st.error(
                        "Le serveur n'a pas retourné un fichier PDF valide."
                    )

                else:
                    st.session_state["generated_pdf"] = response.content

            except requests.RequestException as error:
                st.error(f"Erreur de connexion : {error}")

    pdf_content = st.session_state.get("generated_pdf")

    if pdf_content:
        document = result.get("document", {})
        filename = document.get("filename", "document")

        st.download_button(
            label="⬇️ Télécharger le rapport PDF",
            data=pdf_content,
            file_name=f"rapport_architectural_{filename}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
