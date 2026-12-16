
import html
import io
import json
import zipfile

import streamlit as st
import streamlit.components.v1 as components


DIAGRAM_ORDER = [
    "use_case",
    "class",
    "sequence",
    "activity",
    "component",
    "er"
]


def render_mermaid(code: str, height: int = 520):
    """Affiche un diagramme Mermaid dans Streamlit."""

    escaped_code = html.escape(code)

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                margin: 0;
                padding: 12px;
                font-family: Arial, sans-serif;
                background: white;
            }}

            .diagram-container {{
                width: 100%;
                overflow: auto;
                display: flex;
                justify-content: center;
            }}

            .mermaid {{
                min-width: 100%;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="diagram-container">
            <pre class="mermaid">{escaped_code}</pre>
        </div>

        <script type="module">
            import mermaid from
            'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';

            mermaid.initialize({{
                startOnLoad: true,
                theme: 'default',
                securityLevel: 'strict',
                flowchart: {{
                    useMaxWidth: false,
                    htmlLabels: true
                }}
            }});
        </script>
    </body>
    </html>
    """

    components.html(
        html_content,
        height=height,
        scrolling=True
    )


def create_zip(diagrams: dict) -> bytes:
    """Crée une archive ZIP contenant les sources Mermaid."""

    buffer = io.BytesIO()

    with zipfile.ZipFile(
        buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED
    ) as archive:

        for key in DIAGRAM_ORDER:
            diagram = diagrams.get(key)

            if diagram:
                filename = f"{key}.mmd"
                archive.writestr(
                    filename,
                    diagram.get("code", "")
                )

        archive.writestr(
            "diagrams.json",
            json.dumps(
                diagrams,
                ensure_ascii=False,
                indent=4
            )
        )

    buffer.seek(0)
    return buffer.getvalue()


def render_diagrams_page(result: dict | None):
    """Affiche l'espace de modélisation UML."""

    st.title("📐 Espace de modélisation UML")

    st.markdown(
        "Visualisez les modèles générés automatiquement "
        "à partir des exigences de votre cahier des charges."
    )

    if not result:
        st.warning(
            "Aucune analyse disponible. "
            "Commencez par analyser un document dans la page "
            "'Analyse documentaire'."
        )
        return

    diagrams = result.get("diagrams", {})

    if not diagrams:
        st.warning(
            "Les diagrammes ne sont pas disponibles dans cette analyse. "
            "Relancez l'analyse du document avec la nouvelle version."
        )
        return

    document = result.get("document", {})

    st.caption(
        f"Document analysé : {document.get('filename', 'Non disponible')}"
    )

    # --------------------------------------------------------
    # Informations extraites
    # --------------------------------------------------------

    st.markdown("### Informations détectées")

    entities = result.get("detected_entities", [])
    actors = result.get("detected_actors", [])
    actions = result.get("detected_actions", [])

    col1, col2, col3 = st.columns(3)

    col1.metric("Entités", len(entities))
    col2.metric("Acteurs", len(actors))
    col3.metric("Actions", len(actions))

    with st.expander("Voir les éléments détectés", expanded=True):
        st.markdown("**Entités métier**")
        st.write(", ".join(entities) if entities else "Aucune")

        st.markdown("**Acteurs**")
        st.write(", ".join(actors) if actors else "Aucun")

        st.markdown("**Actions**")
        st.write(", ".join(actions) if actions else "Aucune")

    st.divider()

    # --------------------------------------------------------
    # Téléchargement global
    # --------------------------------------------------------

    st.markdown("### Exportation des diagrammes")

    zip_content = create_zip(diagrams)

    st.download_button(
        label="⬇️ Télécharger tous les diagrammes (ZIP)",
        data=zip_content,
        file_name="diagrammes_uml.zip",
        mime="application/zip",
        use_container_width=True
    )

    st.divider()

    # --------------------------------------------------------
    # Affichage des six diagrammes
    # --------------------------------------------------------

    tabs = st.tabs([
        "Cas d'utilisation",
        "Classes",
        "Séquence",
        "Activité",
        "Composants",
        "Entité-association"
    ])

    for tab, key in zip(tabs, DIAGRAM_ORDER):

        diagram = diagrams.get(key)

        with tab:

            if not diagram:
                st.warning("Ce diagramme n'est pas disponible.")
                continue

            st.subheader(diagram.get("title", key))
            st.caption(diagram.get("description", ""))

            code = diagram.get("code", "")

            render_mermaid(code)

            st.download_button(
                label="Télécharger ce diagramme",
                data=code,
                file_name=f"{key}.mmd",
                mime="text/plain",
                key=f"download_{key}"
            )

            with st.expander("Consulter le code Mermaid"):
                st.code(code, language="text")

    st.divider()

    st.caption(
        "Les diagrammes sont des propositions générées à partir "
        "des exigences détectées. Les associations, cardinalités, "
        "attributs et scénarios doivent être validés par un concepteur."
    )
