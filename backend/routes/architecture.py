from typing import Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.llm_service import compare_architectures
from backend.services.diagram_service import generate_diagrams
from models.custom_ai.inference import get_architecture_engine
from models.custom_ai.trainer import run_training
from models.custom_ai.evaluator import evaluate_on_test

router = APIRouter(
    prefix="/architecture",
    tags=["Architecture"],
)


class ArchitectureRequest(BaseModel):
    fr: list[str]
    nfr: list[str]


class DiagramRequest(BaseModel):
    fr: list[str] = []
    nfr: list[str] = []
    analysis: dict[str, Any] | None = None


@router.post("/compare")
def compare(request: ArchitectureRequest):
    if not request.fr and not request.nfr:
        raise HTTPException(
            status_code=400,
            detail="At least one requirement is necessary.",
        )

    try:
        result = compare_architectures(request.fr, request.nfr)
        return {
            "status": "success",
            "architecture_analysis": result,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/diagram")
def create_diagram(request: DiagramRequest):
    if not request.analysis and not request.fr and not request.nfr:
        raise HTTPException(
            status_code=400,
            detail="Requirements or architecture analysis are required.",
        )

    try:
        analysis = request.analysis
        if analysis is None:
            analysis = compare_architectures(request.fr, request.nfr)

        diagrams = generate_diagrams(
            architecture_analysis=analysis,
            fr=request.fr,
            nfr=request.nfr,
        )

        return {
            "status": "success",
            "analysis": analysis,
            "diagrams": diagrams,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model-info")
def get_model_info():
    """Return metadata, dataset info, training curves, and test evaluation metrics."""
    engine = get_architecture_engine()
    return engine.get_model_info()


@router.post("/retrain")
def retrain_model():
    """Retrain ArchTransformerNet from scratch, evaluate on test set, and reload weights."""
    try:
        train_summary = run_training()
        eval_report = evaluate_on_test()
        engine = get_architecture_engine()
        engine.load()
        return {
            "status": "success",
            "training": train_summary,
            "evaluation": eval_report,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
