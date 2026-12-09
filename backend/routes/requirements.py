from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel
from backend.services.ml_service import (
    classify_requirement,
    classify_requirements_batch,
)
from backend.services.document_service import (
    SUPPORTED_EXTENSIONS,
    extract_text_from_file,
    split_requirements,
)

router = APIRouter(
    prefix="/requirements",
    tags=["Requirements"],
)


class RequirementRequest(BaseModel):
    text: str


class BatchRequirementRequest(BaseModel):
    requirements: list[str]


@router.post("/analyze")
def analyze_requirement(request: RequirementRequest):
    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Requirement cannot be empty",
        )

    return classify_requirement(request.text)


@router.post("/analyze-batch")
def analyze_requirements_batch(request: BatchRequirementRequest):
    cleaned = [r.strip() for r in request.requirements if r and r.strip()]
    if not cleaned:
        raise HTTPException(
            status_code=400,
            detail="At least one non-empty requirement is required.",
        )

    return classify_requirements_batch(cleaned)


def _validate_and_extract(file: UploadFile, content: bytes) -> tuple[str, list[str]]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nom de fichier manquant.")

    lower_name = file.filename.lower()
    if not any(lower_name.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail="Format non supporté. Veuillez importer un fichier PDF, DOCX ou TXT.",
        )

    if not content:
        raise HTTPException(status_code=400, detail="Le fichier importé est vide.")

    try:
        extracted_text = extract_text_from_file(content, file.filename)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Impossible d'extraire le texte du fichier : {exc}",
        ) from exc

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Aucun texte exploitable n'a été trouvé dans le document.",
        )

    requirements = split_requirements(extracted_text)
    return extracted_text, requirements


@router.post("/extract")
async def extract_document(file: UploadFile = File(...)):
    content = await file.read()
    extracted_text, requirements = _validate_and_extract(file, content)
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "candidate_requirements": requirements,
        "candidate_count": len(requirements),
    }


@router.post("/upload")
async def upload_and_analyze(file: UploadFile = File(...)):
    content = await file.read()
    extracted_text, requirements = _validate_and_extract(file, content)

    if not requirements:
        raise HTTPException(
            status_code=400,
            detail="Aucune exigence exploitable n'a pu être extraite du document.",
        )

    analysis = classify_requirements_batch(requirements)
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "requirements": analysis["requirements"],
        "statistics": analysis["statistics"],
    }
