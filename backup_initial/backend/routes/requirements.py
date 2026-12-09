from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.ml_service import classify_requirement

router = APIRouter(
    prefix="/requirements",
    tags=["Requirements"]
)


class RequirementRequest(BaseModel):
    text: str


@router.post("/analyze")
def analyze_requirement(request: RequirementRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Requirement cannot be empty"
        )

    result = classify_requirement(request.text)

    return result