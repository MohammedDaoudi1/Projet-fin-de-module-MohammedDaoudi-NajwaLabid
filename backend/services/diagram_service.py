from models.custom_ai.inference import build_mermaid_diagrams


def generate_diagrams(
    architecture_analysis: dict,
    fr: list[str] | None = None,
    nfr: list[str] | None = None,
) -> dict[str, str]:
    """Generate 3 Mermaid diagrams from the structured predictions of our custom AI model."""
    return build_mermaid_diagrams(architecture_analysis, fr=fr, nfr=nfr)
