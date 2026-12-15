import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
APP_API_KEY = os.getenv("APP_API_KEY", "")


def _headers() -> dict[str, str]:
    if APP_API_KEY:
        return {"X-API-Key": APP_API_KEY}
    return {}


def check_health() -> tuple[bool, dict]:
    """Check if the FastAPI backend is reachable and healthy."""
    try:
        resp = requests.get(f"{API_URL}/health", headers=_headers(), timeout=4)
        if resp.status_code == 200:
            return True, resp.json()
        return False, {"error": f"HTTP {resp.status_code}"}
    except requests.RequestException as exc:
        return False, {"error": str(exc)}


def extract_document(file_bytes: bytes, filename: str) -> dict:
    """Call POST /requirements/extract to extract raw text from PDF/DOCX/TXT."""
    files = {"file": (filename, file_bytes)}
    resp = requests.post(
        f"{API_URL}/requirements/extract",
        files=files,
        headers=_headers(),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def upload_and_analyze(file_bytes: bytes, filename: str) -> dict:
    """Call POST /requirements/upload to extract and classify requirements."""
    files = {"file": (filename, file_bytes)}
    resp = requests.post(
        f"{API_URL}/requirements/upload",
        files=files,
        headers=_headers(),
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def analyze_batch(requirements: list[str]) -> dict:
    """Call POST /requirements/analyze-batch to classify a list of requirements."""
    resp = requests.post(
        f"{API_URL}/requirements/analyze-batch",
        json={"requirements": requirements},
        headers=_headers(),
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def compare_architectures(fr: list[str], nfr: list[str]) -> dict:
    """Call POST /architecture/compare to compare Monolithique, Microservices, and Serverless."""
    resp = requests.post(
        f"{API_URL}/architecture/compare",
        json={"fr": fr, "nfr": nfr},
        headers=_headers(),
        timeout=600,
    )
    resp.raise_for_status()
    return resp.json()


def generate_diagrams(fr: list[str], nfr: list[str], analysis: dict) -> dict:
    """Call POST /architecture/diagram to generate the 3 Mermaid diagrams."""
    resp = requests.post(
        f"{API_URL}/architecture/diagram",
        json={"fr": fr, "nfr": nfr, "analysis": analysis},
        headers=_headers(),
        timeout=600,
    )
    resp.raise_for_status()
    return resp.json()


def generate_pdf_report(payload: dict) -> bytes:
    """Call POST /report/pdf and return raw PDF bytes."""
    resp = requests.post(
        f"{API_URL}/report/pdf",
        json=payload,
        headers=_headers(),
        timeout=60,
    )
    resp.raise_for_status()
    return resp.content


def get_model_info() -> dict:
    """Call GET /architecture/model-info to retrieve custom AI architecture, curves and metrics."""
    resp = requests.get(
        f"{API_URL}/architecture/model-info",
        headers=_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def retrain_model() -> dict:
    """Call POST /architecture/retrain to retrain the PyTorch model from scratch."""
    resp = requests.post(
        f"{API_URL}/architecture/retrain",
        headers=_headers(),
        timeout=600,
    )
    resp.raise_for_status()
    return resp.json()
