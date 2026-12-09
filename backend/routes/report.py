from typing import Any
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from backend.services.report_service import generate_pdf_report

router = APIRouter(
    prefix="/report",
    tags=["Report"],
)


class ReportRequest(BaseModel):
    project_name: str = "Projet Logiciel"
    filename: str = "Cahier des charges"
    extracted_text: str = ""
    requirements: list[dict[str, Any]] = []
    statistics: dict[str, Any] = {}
    architecture_analysis: dict[str, Any] = {}
    diagrams: dict[str, str] = {}


@router.post("/pdf")
def export_pdf_report(request: ReportRequest):
    try:
        pdf_bytes = generate_pdf_report(request.model_dump())
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="rapport_architecture.pdf"'
            },
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du PDF : {exc}") from exc
