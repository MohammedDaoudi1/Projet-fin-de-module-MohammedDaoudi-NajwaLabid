import ollama


def compare_architectures(fr, nfr):

    prompt = f"""
    Tu es un architecte logiciel senior.

    Analyse les exigences suivantes.

    EXIGENCES FONCTIONNELLES :
    {fr}

    EXIGENCES NON FONCTIONNELLES :
    {nfr}

    Compare les trois architectures :

    1. Monolithique
    2. Microservices
    3. Serverless

    Critères obligatoires :
    - Coût
    - Performance
    - Scalabilité
    - Sécurité
    - Maintenabilité
    - Complexité de développement
    - Facilité de déploiement

    IMPORTANT :
    - Ne favorise aucune architecture par défaut.
    - Ne suppose pas que les microservices sont toujours meilleurs.
    - Justifie chaque note avec les exigences fournies.
    - Identifie les informations manquantes.
    - Signale les compromis techniques.
    - Distingue les faits des hypothèses.

    Attribue à chaque architecture une note de 1 à 5
    pour chaque critère.

    Présente un tableau comparatif.

    Termine par :
    1. Architecture recommandée.
    2. Justification détaillée.
    3. Technologies recommandées.
    4. Risques et limites.
    5. Conditions qui pourraient modifier la recommandation.

    Réponds en français.
    """

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]