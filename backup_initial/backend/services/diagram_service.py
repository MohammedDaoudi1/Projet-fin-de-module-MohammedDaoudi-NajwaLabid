
import ollama
import re

def generate_diagram(architecture_analysis):

    prompt = f"""
    Tu es un architecte logiciel expert en modélisation C4.

    À partir de cette analyse :

    {architecture_analysis}

    Génère un diagramme Mermaid représentant
    l'architecture recommandée.

    Règles :
    - Utilise graph TD.
    - Identifie les utilisateurs.
    - Identifie le frontend.
    - Identifie le backend.
    - Identifie les services métier.
    - Identifie la base de données.
    - Montre les relations entre composants.

    Retourne uniquement le code Mermaid.
    Pas de commentaires ni d'explications.
    """

    response = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": prompt}]
    )

    diagram = response["message"]["content"]

    diagram = re.sub(r"```mermaid|```", "", diagram).strip()

    return diagram
