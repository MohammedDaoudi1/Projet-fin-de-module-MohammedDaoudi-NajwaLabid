from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.llm_service import compare_architectures
from backend.services.diagram_service import generate_diagram
router = APIRouter(
    prefix="/architecture",
    tags=["Architecture"]
)


class ArchitectureRequest(BaseModel):
    fr: list[str]
    nfr: list[str]


@router.post("/compare")
def compare(request: ArchitectureRequest):

    if not request.fr and not request.nfr:
        raise HTTPException(
            status_code=400,
            detail="At least one requirement is necessary."
        )

    try:
        result = compare_architectures(
            request.fr,
            request.nfr
        )

        return {
            "status": "success",
            "architecture_analysis": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.post("/diagram")
def create_diagram(request: ArchitectureRequest):

    if not request.fr and not request.nfr:
        raise HTTPException(
            status_code=400,
            detail="Requirements are required."
        )

    try:
        analysis = compare_architectures(
            request.fr,
            request.nfr
        )

        diagram = generate_diagram(analysis)

        return {
            "status": "success",
            "analysis": analysis,
            "diagram": diagram
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )