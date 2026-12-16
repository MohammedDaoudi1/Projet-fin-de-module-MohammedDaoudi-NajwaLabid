
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services.architecture_service import analyze_requirements

router = APIRouter(
    prefix="/api/v1/architecture",
    tags=["Architecture"]
)


class ArchitectureRequest(BaseModel):
    requirements: list[str] = Field(
        ...,
        min_length=1,
        description="Liste des exigences fonctionnelles et non fonctionnelles"
    )


@router.post("/analyze")
def analyze_architecture(request: ArchitectureRequest):
    try:
        return analyze_requirements(request.requirements)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur d'analyse architecturale : {str(error)}"
        )
