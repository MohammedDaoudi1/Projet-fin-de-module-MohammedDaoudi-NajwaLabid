import ollama

def analyze_architecture(fr, nfr):

    prompt = f"""
    Tu es un architecte logiciel expert.

    Voici les exigences fonctionnelles :
    {fr}

    Voici les exigences non fonctionnelles :
    {nfr}

    Ta mission :

    1. Analyser les exigences.
    2. Proposer trois architectures :
       - Monolithique
       - Microservices
       - Serverless

    3. Comparer ces architectures selon :
       - Coût
       - Performance
       - Scalabilité
       - Sécurité
       - Maintenabilité

    4. Recommander la meilleure architecture.
    5. Justifier ton choix.
    6. Proposer les technologies adaptées.

    Réponds en français avec une présentation structurée.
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