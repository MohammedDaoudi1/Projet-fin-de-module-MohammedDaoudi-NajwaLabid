import json
import re
import ollama
from backend.config import settings


def _clean_mermaid(code: str, default_header: str = "flowchart TD") -> str:
    """Strip markdown fences and normalize Mermaid diagram syntax."""
    if not code:
        return ""
    cleaned = code.strip()
    cleaned = re.sub(r"^```(?:mermaid)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()

    valid_starts = ("graph ", "flowchart ", "sequenceDiagram", "classDiagram", "C4")
    if not any(cleaned.startswith(prefix) for prefix in valid_starts):
        cleaned = f"{default_header}\n{cleaned}"
    return cleaned


def _parse_diagrams_json(raw_content: str) -> dict:
    cleaned = raw_content.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return {}


def generate_diagrams(
    architecture_analysis: dict,
    fr: list[str] | None = None,
    nfr: list[str] | None = None,
) -> dict[str, str]:
    """Generate 3 coherent Mermaid diagrams (global, components, deployment) via Ollama."""
    recommended = architecture_analysis.get("recommended_architecture", {})
    arch_name = recommended.get("name", "Monolithique")
    justification = recommended.get("justification", "")
    technologies = recommended.get("technologies", [])
    summary = architecture_analysis.get("project_summary", "")

    fr_list = "\n".join(f"- {x}" for x in (fr or [])[:15]) or "- Non précisées"
    nfr_list = "\n".join(f"- {x}" for x in (nfr or [])[:15]) or "- Non précisées"
    tech_str = ", ".join(technologies) if technologies else "Technologies web standards"

    prompt = f"""Tu es un architecte logiciel expert en modélisation Mermaid.
Génère EXACTEMENT 3 diagrammes Mermaid distincts, lisibles et cohérents avec l'architecture recommandée et les exigences réelles ci-dessous.

ARCHITECTURE RECOMMANDÉE : {arch_name}
RÉSUMÉ DU PROJET : {summary}
JUSTIFICATION : {justification}
TECHNOLOGIES : {tech_str}

EXIGENCES FONCTIONNELLES (extrait) :
{fr_list}

EXIGENCES NON FONCTIONNELLES (extrait) :
{nfr_list}

RÈGLES MERMAID STRICTES :
1. Utilise UNIQUEMENT la syntaxe `flowchart TD` ou `flowchart LR` (pas de C4Context expérimental).
2. Mets tous les libellés contenant des espaces, accents ou parenthèses entre guillemets doubles, par exemple : `UI["Interface Web (React)"]`.
3. N'utilise PAS de balises HTML (`<br>`, `<b>`) dans les labels.
4. Les 3 diagrammes doivent refléter spécifiquement l'architecture "{arch_name}" et les exigences du projet :
   - `global_architecture` : Vue d'ensemble (Acteurs/Utilisateurs -> Passerelle/Frontend -> Couche Applicative/Services -> Données/Stockage -> Services externes).
   - `component_diagram` : Diagramme de composants détaillant les modules métier issus des exigences FR/NFR (ex: Authentification, Gestion métier, Sécurité/Logs, Accès Données) avec des `subgraph`.
   - `deployment_diagram` : Diagramme de déploiement (Poste Client, Serveur/Cloud/Conteneurs, Base de données, Pare-feu/HTTPS, Sauvegardes/Monitoring) cohérent avec "{arch_name}".

Réponds STRICTEMENT en JSON valide avec ces 3 clés :
{{
  "global_architecture": "flowchart TD\\n  ...",
  "component_diagram": "flowchart LR\\n  ...",
  "deployment_diagram": "flowchart TD\\n  ..."
}}"""

    response = ollama.chat(
        model=settings.OLLAMA_MODEL,
        format="json",
        options={"temperature": 0.1, "num_predict": 900, "num_ctx": 2048},
        messages=[{"role": "user", "content": prompt}],
    )

    parsed = _parse_diagrams_json(response["message"]["content"])

    global_diag = _clean_mermaid(parsed.get("global_architecture", ""), "flowchart TD")
    comp_diag = _clean_mermaid(parsed.get("component_diagram", ""), "flowchart LR")
    deploy_diag = _clean_mermaid(parsed.get("deployment_diagram", ""), "flowchart TD")

    if not global_diag or len(global_diag) < 25:
        global_diag = (
            "flowchart TD\n"
            '  User["Utilisateurs"] --> FE["Interface Web"]\n'
            f'  FE --> Core["Backend ({arch_name})"]\n'
            '  Core --> DB[("Base de données")]'
        )
    if not comp_diag or len(comp_diag) < 25:
        comp_diag = (
            "flowchart LR\n"
            f'  subgraph App["Composants - {arch_name}"]\n'
            '    Auth["Authentification & Sécurité"]\n'
            '    Biz["Logique Métier"]\n'
            '    Data["Accès aux Données"]\n'
            "  end\n"
            "  Auth --> Biz\n"
            "  Biz --> Data"
        )
    if not deploy_diag or len(deploy_diag) < 25:
        deploy_diag = (
            "flowchart TD\n"
            '  Client["Navigateur Client"] -->|HTTPS| Server["Serveur Applicatif"]\n'
            f'  subgraph Infra["Environnement {arch_name}"]\n'
            '    Server --> DBNode["Serveur Base de Données"]\n'
            "  end"
        )

    return {
        "global_architecture": global_diag,
        "component_diagram": comp_diag,
        "deployment_diagram": deploy_diag,
    }
