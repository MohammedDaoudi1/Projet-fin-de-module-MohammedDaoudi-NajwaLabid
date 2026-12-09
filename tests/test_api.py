import io
from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfReader
from backend.main import app

client = TestClient(app)


def test_health_and_home():
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert r_home.json()["status"] == "online"

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "healthy"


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
