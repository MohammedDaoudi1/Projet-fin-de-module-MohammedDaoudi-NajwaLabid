
from typing import Any

from backend.services.document_service import extract_document
from backend.services.architecture_service import analyze_requirements
from backend.services.diagram_service import generate_all_diagrams


class AnalysisService:
    """Orchestre l'analyse complète et la modélisation UML."""

    def analyze_document(
        self,
        filename: str,
        file_content: bytes
    ) -> dict[str, Any]:

        # 1. Extraction du document
        document_result = extract_document(
            filename=filename,
            file_content=file_content
        )

        requirements = document_result["requirements"]

        if not requirements:
            raise ValueError(
                "Aucune exigence détectée dans le document. "
                "Vérifiez son contenu ou sa formulation."
            )

        # 2. Classification et recommandation architecturale
        architecture_result = analyze_requirements(requirements)

        recommendation = architecture_result["recommendation"]

        # 3. Génération des six diagrammes adaptés au document
        diagram_result = generate_all_diagrams(
            requirements=requirements,
            architecture_id=recommendation["id"]
        )

        # 4. Construction du résultat global
        return {
            "success": True,

            "document": {
                "filename": document_result["filename"],
                "extension": document_result["extension"],
                "text_length": document_result["text_length"],
                "word_count": document_result["word_count"],
                "requirements_count": document_result["requirements_count"]
            },

            "extracted_text": document_result["extracted_text"],

            "requirements": architecture_result["classification"],

            "ambiguity_count": architecture_result["ambiguity_count"],

            "recommendation": recommendation,

            "ranking": architecture_result["ranking"],

            "diagram": architecture_result["diagram"],

            "diagrams": diagram_result["diagrams"],

            "detected_entities": diagram_result["entities"],

            "detected_actors": diagram_result["actors"],

            "detected_actions": diagram_result["actions"],

            "diagram_generation_method": diagram_result["generation_method"],

            "method": architecture_result["method"]
        }


analysis_service = AnalysisService()


def analyze_document(
    filename: str,
    file_content: bytes
) -> dict[str, Any]:

    return analysis_service.analyze_document(
        filename=filename,
        file_content=file_content
    )
