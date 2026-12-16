
from pathlib import Path
import re
from typing import Any

from pypdf import PdfReader
from docx import Document
from io import BytesIO


class DocumentService:
    """Extraction de texte et identification des exigences."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}

    REQUIREMENT_PATTERNS = [
        r"\bshall\b",
        r"\bmust\b",
        r"\bshould\b",
        r"\bwill\b",
        r"\bhas to\b",
        r"\bneeds to\b",
        r"\brequires?\b",
        r"\bthe system\b",
        r"\bthe application\b",
        r"\bthe user shall\b",
        r"\bdoit\b",
        r"\bdoivent\b",
        r"\bdevra\b",
        r"\bdevront\b",
        r"\bpermet(?:tre)?\b",
        r"\bl'application\b",
        r"\ble système\b",
        r"\bl'utilisateur\b"
    ]

    def extract_text(
        self,
        filename: str,
        file_content: bytes
    ) -> dict[str, Any]:
        """Extrait le texte d'un PDF ou d'un DOCX."""

        extension = Path(filename).suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                "Format non supporté. Utilisez un fichier PDF ou DOCX."
            )

        if not file_content:
            raise ValueError("Le fichier est vide.")

        if extension == ".pdf":
            text = self._extract_pdf(file_content)

        else:
            text = self._extract_docx(file_content)

        text = self._clean_text(text)

        if not text:
            raise ValueError(
                "Aucun texte n'a été extrait du document. "
                "Le PDF est peut-être scanné ou le document est vide."
            )

        requirements = self.extract_requirements(text)

        return {
            "filename": filename,
            "extension": extension,
            "text_length": len(text),
            "word_count": len(text.split()),
            "requirements_count": len(requirements),
            "extracted_text": text,
            "requirements": requirements
        }

    def _extract_pdf(self, content: bytes) -> str:
        """Extraction du texte d'un fichier PDF."""

        reader = PdfReader(BytesIO(content))

        pages_text = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""

            if page_text.strip():
                pages_text.append(page_text)

        return "\n".join(pages_text)

    def _extract_docx(self, content: bytes) -> str:
        """Extraction du texte d'un fichier Word."""

        document = Document(BytesIO(content))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Extraction complémentaire des tableaux Word
        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if cells:
                    paragraphs.append(" | ".join(cells))

        return "\n".join(paragraphs)

    def _clean_text(self, text: str) -> str:
        """Nettoyage du texte extrait."""

        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def extract_requirements(self, text: str) -> list[str]:
        """Identifie les phrases susceptibles d'être des exigences."""

        # Découpage par lignes puis par ponctuation de fin de phrase.
        fragments = re.split(
            r"(?<=[.!?])\s+|\n+",
            text
        )

        requirements = []
        seen = set()

        for fragment in fragments:
            candidate = fragment.strip()

            if len(candidate.split()) < 4:
                continue

            normalized = candidate.lower()

            is_requirement = any(
                re.search(pattern, normalized)
                for pattern in self.REQUIREMENT_PATTERNS
            )

            if is_requirement and normalized not in seen:
                requirements.append(candidate)
                seen.add(normalized)

        return requirements


document_service = DocumentService()


def extract_document(
    filename: str,
    file_content: bytes
) -> dict[str, Any]:
    return document_service.extract_text(filename, file_content)
