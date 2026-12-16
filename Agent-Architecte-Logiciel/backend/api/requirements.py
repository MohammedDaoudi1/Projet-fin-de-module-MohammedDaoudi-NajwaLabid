
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services.classifier_service import classify_requirement

router = APIRouter(
    prefix="/api/v1/requirements",
    tags=["Requirements"]
)


class RequirementRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        description="Texte de l'exigence à classifier"
    )


class ClassificationResponse(BaseModel):
    requirement: str
    classification: str
    confidence: float
    probabilities: dict[str, float]
    description: str


@router.post(
    "/classify",
    response_model=ClassificationResponse
)
def classify_requirement_endpoint(
    request: RequirementRequest
):
    try:
        result = classify_requirement(request.text)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur de classification : {str(error)}"
        )
