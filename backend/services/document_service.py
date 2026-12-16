import io
import re
from pypdf import PdfReader
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """Extract plain text from PDF, DOCX, or TXT file bytes."""
    lower_name = filename.lower()

    if lower_name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        pages_text = []
        for page in reader.pages:
            content = page.extract_text()
            if content and content.strip():
                pages_text.append(content.strip())
        return "\n".join(pages_text)

    if lower_name.endswith(".docx"):
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
        return "\n".join(paragraphs)

    if lower_name.endswith(".txt"):
        for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
            try:
                return file_bytes.decode(encoding)
            except UnicodeDecodeError:
                continue
        return file_bytes.decode("utf-8", errors="replace")

    raise ValueError(f"Format de fichier non supporté : {filename}. Formats acceptés : PDF, DOCX, TXT.")


def _clean_requirement_line(line: str) -> str:
    """Remove leading bullet points, numbering, or requirement IDs while keeping meaningful text."""
    cleaned = line.strip()
    cleaned = re.sub(r"^(?:[-*•▪◦]+|\d+[.)]\s*|[A-Za-z]{1,5}[-_]\d+\s*[:\-–]\s*)", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _is_noise_line(line: str) -> bool:
    """Filter out headings, page numbers, and non-requirement lines."""
    if len(line) < 15:
        return True
    lower = line.lower()
    if re.match(r"^page\s+\d+(\s*/\s*\d+)?$", lower):
        return True
    if re.match(r"^\d+(\.\d+)*\s*$", line):
        return True
    # Short all-caps headers without punctuation
    if line.isupper() and len(line.split()) <= 6:
        return True
    return False


def split_requirements(text: str) -> list[str]:
    """Split extracted specification text into a clean list of candidate requirements."""
    if not text or not text.strip():
        return []

    raw_lines = text.splitlines()
    requirements: list[str] = []
    seen: set[str] = set()

    for raw_line in raw_lines:
        cleaned = _clean_requirement_line(raw_line)
        if not cleaned or _is_noise_line(cleaned):
            continue

        # If a single line contains multiple sentences, split only when very long (>240 chars)
        if len(cleaned) > 240:
            sentences = re.split(r"(?<=[.!?])\s+(?=[A-ZÀÂÉÈÊËÎÏÔÙÛÜÇ])", cleaned)
        else:
            sentences = [cleaned]

        for sentence in sentences:
            candidate = sentence.strip()
            if _is_noise_line(candidate):
                continue
            key = candidate.lower()
            if key not in seen:
                seen.add(key)
                requirements.append(candidate)

    return requirements
