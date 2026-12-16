
from io import BytesIO
from pathlib import Path
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from backend.services.report_service import generate_report

router = APIRouter(
    prefix="/api/v1/reports",
    tags=["Reports"]
)


class ReportRequest(BaseModel):
    analysis: dict = Field(
        ...,
        description="Résultat complet de l'analyse architecturale"
    )


@router.post("/generate")
def generate_report_endpoint(request: ReportRequest):

    try:
        pdf_content = generate_report(request.analysis)

        document = request.analysis.get("document", {})
        original_name = document.get("filename", "document")

        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            Path(original_name).stem
        )

        filename = f"rapport_architectural_{safe_name}.pdf"

        return StreamingResponse(
            BytesIO(pdf_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{filename}"'
                )
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur de génération PDF : {str(error)}"
        )
