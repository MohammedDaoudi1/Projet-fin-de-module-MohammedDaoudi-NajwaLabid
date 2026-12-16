
from fastapi import FastAPI

from backend.api.requirements import router as requirements_router
from backend.api.architecture import router as architecture_router
from backend.api.documents import router as documents_router
from backend.api.reports import router as reports_router

app = FastAPI(
    title="Intelligent Software Architect Agent",
    description=(
        "Agent intelligent pour l'analyse des exigences, "
        "la recommandation architecturale et la génération de rapports."
    ),
    version="1.0.0"
)


@app.get("/", tags=["General"])
def root():
    return {
        "message": "Intelligent Software Architect Agent API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}


app.include_router(requirements_router)
app.include_router(architecture_router)
app.include_router(documents_router)
app.include_router(reports_router)
