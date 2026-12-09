from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import requirements
from backend.routes import architecture
app = FastAPI(
    title="Agent Architecte Logiciel API",
    description="API REST locale pour l'analyse et la conception logicielle",
    version="1.0"
)
app.include_router(requirements.router)


app.include_router(architecture.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "message": "Agent Architecte API fonctionne !",
        "status": "online"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }