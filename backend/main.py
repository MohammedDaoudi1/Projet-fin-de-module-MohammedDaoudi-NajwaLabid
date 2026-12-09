from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings
from backend.routes import architecture, report, requirements


def verify_api_key(x_api_key: str | None = Header(default=None)):
    """Optional API key guard active only when APP_API_KEY is configured in .env."""
    if settings.APP_API_KEY and x_api_key != settings.APP_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


app = FastAPI(
    title="Agent Architecte Logiciel API",
    description="API REST locale pour l'analyse et la conception logicielle",
    version="2.0",
    dependencies=[Depends(verify_api_key)],
)

app.include_router(requirements.router)
app.include_router(architecture.router)
app.include_router(report.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Agent Architecte API fonctionne !",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "ollama_model": settings.OLLAMA_MODEL,
    }
