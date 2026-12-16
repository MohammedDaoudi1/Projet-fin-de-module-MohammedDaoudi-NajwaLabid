
from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.services.document_service import extract_document
from backend.services.analysis_service import analyze_document

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/extract")
async def extract_document_endpoint(
    file: UploadFile = File(...)
):
    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Le fichier dépasse la limite de 10 Mo."
            )

        result = extract_document(
            filename=file.filename or "",
            file_content=content
        )

        return {
            "success": True,
            "message": "Extraction terminée.",
            "data": result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    finally:
        await file.close()


@router.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...)
):
    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Le fichier dépasse la limite de 10 Mo."
            )

        result = analyze_document(
            filename=file.filename or "",
            file_content=content
        )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur durant l'analyse : {str(error)}"
        )

    finally:
        await file.close()
