import io
import os
import sys
from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfReader
from backend.main import app
from models.custom_ai.tokenizer import ArchitectureTokenizer
from models.custom_ai.inference import get_architecture_engine

client = TestClient(app)


def test_no_ollama_dependency():
    assert "ollama" not in sys.modules
    assert not os.path.exists("backend/services/ollama_service.py")


def test_health_and_home():
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert r_home.json()["status"] == "online"

    r_health = client.get("/health")
    assert r_health.status_code == 200
    data = r_health.json()
    assert data["status"] == "healthy"
    assert data["custom_ai_model"] == "ArchTransformerNet-v1"
    assert data["custom_ai_ready"] is True
    assert data["total_parameters"] > 0


def test_custom_tokenizer_and_weights():
    engine = get_architecture_engine()
    assert engine.is_ready
    tok = engine.tokenizer
    assert isinstance(tok, ArchitectureTokenizer)
    assert tok.vocab_size > 20
    ids, mask = tok.encode("<FR> L'utilisateur peut se connecter <NFR> Temps de réponse < 500ms")
    assert len(ids) == tok.max_length
    assert len(mask) == tok.max_length
    assert sum(mask) > 2


def test_single_requirement_analyze():
    resp = client.post(
        "/requirements/analyze",
        json={"text": "The system shall allow users to create an account."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["classification"] in ("FR", "NFR")
    assert 0 <= data["confidence"] <= 100


def test_batch_requirement_analyze():
    resp = client.post(
        "/requirements/analyze-batch",
        json={
            "requirements": [
                "The system shall allow users to log in with email and password.",
                "The application must support 1000 concurrent users with response time under 2 seconds.",
                "The administrator can export monthly sales reports.",
            ]
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["requirements"]) == 3
    stats = data["statistics"]
    assert stats["total"] == 3
    assert stats["fr_count"] + stats["nfr_count"] == 3
    assert abs(stats["fr_percentage"] + stats["nfr_percentage"] - 100.0) < 0.1


def test_upload_txt_document():
    sample_txt = (
        "1. The system shall allow customers to browse products.\n"
        "2. The system must encrypt all passwords using bcrypt.\n"
        "3. Users can add items to their shopping cart.\n"
        "4. The platform shall guarantee 99.9% availability.\n"
    ).encode("utf-8")

    resp = client.post(
        "/requirements/upload",
        files={"file": ("cahier_des_charges.txt", sample_txt, "text/plain")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["filename"] == "cahier_des_charges.txt"
    assert len(data["requirements"]) == 4
    assert data["statistics"]["total"] == 4


def test_upload_docx_document():
    doc = Document()
    doc.add_heading("Cahier des charges", level=1)
    doc.add_paragraph("The system shall allow users to reset their password.")
    doc.add_paragraph("The application must respond in less than 500ms.")
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    resp = client.post(
        "/requirements/upload",
        files={
            "file": (
                "specs.docx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["requirements"]) >= 2


def test_upload_invalid_extension():
    resp = client.post(
        "/requirements/upload",
        files={"file": ("malware.exe", b"binary", "application/octet-stream")},
    )
    assert resp.status_code == 400


def test_architecture_compare_and_diagrams_custom_ai():
    payload = {
        "fr": [
            "L'utilisateur peut créer un compte et se connecter.",
            "Les clients peuvent rechercher des produits et passer commande.",
            "Le système intègre le paiement en ligne.",
        ],
        "nfr": [
            "Le système doit supporter 10 000 utilisateurs simultanés avec haute disponibilité 99.99%.",
            "Toutes les données sensibles doivent être chiffrées.",
        ],
    }
    r_cmp = client.post("/architecture/compare", json=payload)
    assert r_cmp.status_code == 200
    analysis = r_cmp.json()["architecture_analysis"]
    assert analysis["recommended_architecture"]["name"] in ("Monolithique", "Microservices", "Serverless")
    assert len(analysis["architectures"]) == 3
    assert len(analysis["predicted_components"]) >= 1

    r_diag = client.post(
        "/architecture/diagram",
        json={"fr": payload["fr"], "nfr": payload["nfr"], "analysis": analysis},
    )
    assert r_diag.status_code == 200
    diagrams = r_diag.json()["diagrams"]
    assert "flowchart" in diagrams["global_architecture"]
    assert "flowchart" in diagrams["component_diagram"]
    assert "flowchart" in diagrams["deployment_diagram"]


def test_model_info_endpoint():
    resp = client.get("/architecture/model-info")
    assert resp.status_code == 200
    info = resp.json()
    assert info["is_trained"] is True
    assert info["dataset"]["total_samples"] == 600
    assert info["evaluation"]["test_samples"] == 90


def test_pdf_report_generation():
    payload = {
        "project_name": "Gestion Scolaire",
        "filename": "cahier_test.txt",
        "extracted_text": "L'application doit permettre la gestion des notes et garantir 99.9% de disponibilité.",
        "requirements": [
            {"id": 1, "requirement": "L'utilisateur peut se connecter.", "classification": "FR", "confidence": 91.5},
            {"id": 2, "requirement": "Temps de réponse < 1s.", "classification": "NFR", "confidence": 88.2},
        ],
        "statistics": {
            "total": 2,
            "fr_count": 1,
            "nfr_count": 1,
            "fr_percentage": 50.0,
            "nfr_percentage": 50.0,
        },
        "architecture_analysis": {
            "project_summary": "Application de gestion scolaire simple.",
            "architectures": [
                {
                    "name": "Monolithique",
                    "description": "Architecture unifiée.",
                    "avantages": ["Simple à déployer", "Coût réduit"],
                    "inconvenients": ["Scalabilité globale"],
                    "risques": ["Couplage fort si mal structurée"],
                    "scores": {
                        "cout": 5,
                        "performance": 4,
                        "scalabilite": 3,
                        "securite": 4,
                        "maintenabilite": 4,
                        "complexite_developpement": 5,
                        "disponibilite": 4,
                    },
                    "justification": "Adaptée à la taille modérée du projet.",
                }
            ],
            "recommended_architecture": {
                "name": "Monolithique",
                "justification": "Meilleur compromis coût/simplicité pour 2 exigences.",
                "technologies": ["FastAPI", "PostgreSQL", "Streamlit"],
                "conditions_changement": "Passage aux microservices si forte croissance d'équipe.",
            },
            "hypotheses": ["Nombre d'utilisateurs modéré."],
            "informations_manquantes": ["Budget exact non précisé."],
        },
        "diagrams": {
            "global_architecture": "flowchart TD\n  User[Utilisateur] --> App[Monolithe]",
            "component_diagram": "flowchart LR\n  Auth[Auth] --> DB[(DB)]",
            "deployment_diagram": "flowchart TD\n  Client --> Server",
        },
    }

    resp = client.post("/report/pdf", json=payload)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF")

    reader = PdfReader(io.BytesIO(resp.content))
    assert len(reader.pages) >= 1
