
from pathlib import Path
from datetime import datetime
import logging
import unicodedata
import json

from fpdf import FPDF


# ============================================================
# CONFIGURATION
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# CLASSE PDF
# ============================================================

class ArchitectureReport(FPDF):
    """PDF personnalisé pour les rapports d'analyse architecturale."""

    def header(self):
        self.set_font("Arial", "B", 9)
        self.set_text_color(80, 95, 115)

        self.cell(
            0,
            8,
            "INTELLIGENT SOFTWARE ARCHITECT AGENT",
            align="L"
        )

        self.ln(5)

        self.set_draw_color(210, 220, 235)
        self.line(10, self.get_y(), 200, self.get_y())

        self.ln(7)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "", 8)
        self.set_text_color(120, 130, 145)

        self.cell(
            0,
            8,
            f"Rapport genere automatiquement | Page {self.page_no()}",
            align="C"
        )


# ============================================================
# SERVICE DE GENERATION DU RAPPORT
# ============================================================

class ReportService:
    """Génération d'un rapport PDF à partir des résultats d'analyse."""

    def __init__(self):
        self.font_regular = self._find_font(
            ["arial.ttf", "DejaVuSans.ttf"]
        )

        self.font_bold = self._find_font(
            ["arialbd.ttf", "DejaVuSans-Bold.ttf"]
        )

        self.unicode_font_available = False

    # --------------------------------------------------------
    # RECHERCHE DES POLICES
    # --------------------------------------------------------

    @staticmethod
    def _find_font(filenames):
        """Recherche une police Unicode disponible."""

        candidates = [
            Path("C:/Windows/Fonts"),
            Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/share/fonts/truetype/liberation"),
            Path("/usr/share/fonts/truetype/msttcorefonts")
        ]

        for directory in candidates:
            for filename in filenames:
                path = directory / filename

                if path.is_file():
                    return path

        return None

    def _configure_fonts(self, pdf):
        """Configure les polices compatibles avec fpdf2."""

        if self.font_regular and self.font_bold:

            try:
                pdf.add_font(
                    family="ReportFont",
                    style="",
                    fname=str(self.font_regular)
                )

                pdf.add_font(
                    family="ReportFont",
                    style="B",
                    fname=str(self.font_bold)
                )

                self.unicode_font_available = True

                return "ReportFont"

            except Exception:
                logger.exception(
                    "Impossible de charger les polices Unicode."
                )

        self.unicode_font_available = False

        logger.warning(
            "Polices Unicode indisponibles. Utilisation de Arial."
        )

        return "Arial"

    # --------------------------------------------------------
    # NETTOYAGE ET CONVERSION DES DONNEES
    # --------------------------------------------------------

    @staticmethod
    def _clean(value):
        """Convertit une valeur en texte exploitable."""

        if value is None:
            return ""

        if isinstance(value, (dict, list)):
            value = json.dumps(
                value,
                ensure_ascii=False,
                default=str
            )

        return (
            str(value)
            .replace("\x00", "")
            .replace("\r", " ")
            .strip()
        )

    @staticmethod
    def _safe_dict(value):
        """Retourne un dictionnaire valide."""

        return value if isinstance(value, dict) else {}

    @staticmethod
    def _safe_list(value):
        """Retourne une liste valide."""

        return value if isinstance(value, list) else []

    @staticmethod
    def _safe_number(value, default=0.0):
        """Convertit une valeur en nombre."""

        try:
            number = float(value)

            if number != number or number in (float("inf"), float("-inf")):
                return default

            return number

        except (TypeError, ValueError, OverflowError):
            return default

    def _text(self, value):
        """Prépare le texte selon la police utilisée."""

        text = self._clean(value)

        if self.unicode_font_available:
            return text

        # Les polices PDF standards sont limitées à Latin-1.
        text = unicodedata.normalize("NFKD", text)

        return (
            text.encode("latin-1", errors="replace")
            .decode("latin-1")
        )

    # --------------------------------------------------------
    # ELEMENTS GRAPHIQUES
    # --------------------------------------------------------

    def _section_title(self, pdf, title, font):
        pdf.ln(4)

        pdf.set_font(font, "B", 13)
        pdf.set_text_color(35, 75, 125)

        pdf.multi_cell(
            0,
            8,
            self._text(title)
        )

        pdf.set_draw_color(210, 220, 235)

        pdf.line(
            10,
            pdf.get_y(),
            200,
            pdf.get_y()
        )

        pdf.ln(3)

    def _paragraph(self, pdf, text, font, size=10):
        pdf.set_font(font, "", size)
        pdf.set_text_color(45, 55, 70)

        cleaned_text = self._text(text)

        if cleaned_text:
            pdf.multi_cell(
                0,
                6,
                cleaned_text
            )
        else:
            pdf.ln(3)

        pdf.ln(1)

    def _bullet_list(self, pdf, items, font):
        items = self._safe_list(items)

        if not items:
            self._paragraph(
                pdf,
                "Aucun element disponible.",
                font,
                9
            )
            return

        for item in items:

            if isinstance(item, dict):
                item = (
                    item.get("name")
                    or item.get("description")
                    or item.get("text")
                    or self._clean(item)
                )

            self._paragraph(
                pdf,
                "- " + self._clean(item),
                font,
                9
            )

    # --------------------------------------------------------
    # PAGE DE COUVERTURE
    # --------------------------------------------------------

    def _add_cover(self, pdf, result, font):

        document = self._safe_dict(
            result.get("document")
        )

        recommendation = self._safe_dict(
            result.get("recommendation")
        )

        pdf.add_page()
        pdf.ln(22)

        pdf.set_font(font, "B", 23)
        pdf.set_text_color(35, 75, 125)

        pdf.multi_cell(
            0,
            13,
            self._text(
                "Rapport d'analyse architecturale"
            ),
            align="C"
        )

        pdf.ln(8)

        pdf.set_font(font, "", 12)
        pdf.set_text_color(90, 100, 115)

        pdf.multi_cell(
            0,
            8,
            self._text(
                "Analyse intelligente des exigences logicielles"
            ),
            align="C"
        )

        pdf.ln(18)

        pdf.set_font(font, "B", 11)
        pdf.set_text_color(35, 75, 125)

        pdf.cell(
            0,
            8,
            "INFORMATIONS DU DOCUMENT",
            ln=True
        )

        self._paragraph(
            pdf,
            f"Nom : {document.get('filename', 'Non disponible')}",
            font
        )

        self._paragraph(
            pdf,
            f"Format : {document.get('extension', 'Non disponible')}",
            font
        )

        self._paragraph(
            pdf,
            f"Nombre de mots : {document.get('word_count', 0)}",
            font
        )

        requirements = self._safe_list(
            result.get("requirements")
        )

        self._paragraph(
            pdf,
            f"Exigences detectees : {len(requirements)}",
            font
        )

        self._paragraph(
            pdf,
            f"Date de generation : {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            font
        )

        pdf.ln(12)

        pdf.set_font(font, "B", 12)
        pdf.set_text_color(35, 75, 125)

        pdf.multi_cell(
            0,
            8,
            "ARCHITECTURE RECOMMANDEE"
        )

        pdf.set_font(font, "B", 14)
        pdf.set_text_color(30, 100, 75)

        pdf.multi_cell(
            0,
            9,
            self._text(
                recommendation.get(
                    "name",
                    "Recommandation non disponible"
                )
            )
        )

        self._paragraph(
            pdf,
            recommendation.get("description", ""),
            font
        )

        percentage = self._safe_number(
            recommendation.get("percentage", 0)
        )

        pdf.ln(5)

        pdf.set_font(font, "B", 11)
        pdf.set_text_color(35, 75, 125)

        pdf.cell(
            0,
            8,
            f"Score relatif : {percentage:.2f} %",
            ln=True
        )

    # --------------------------------------------------------
    # CLASSIFICATION DES EXIGENCES
    # --------------------------------------------------------

    def _add_requirements(self, pdf, result, font):

        requirements = self._safe_list(
            result.get("requirements")
        )

        pdf.add_page()

        self._section_title(
            pdf,
            "1. Classification des exigences",
            font
        )

        if not requirements:
            self._paragraph(
                pdf,
                "Aucune exigence disponible.",
                font
            )
            return

        for index, item in enumerate(requirements, start=1):

            if not isinstance(item, dict):
                continue

            requirement = item.get("requirement", "")
            classification = item.get("classification", "")

            confidence = self._safe_number(
                item.get("confidence", 0)
            )

            pdf.set_font(font, "B", 10)
            pdf.set_text_color(35, 75, 125)

            pdf.multi_cell(
                0,
                6,
                self._text(
                    f"Exigence {index} - {classification}"
                )
            )

            self._paragraph(
                pdf,
                requirement,
                font,
                9
            )

            self._paragraph(
                pdf,
                f"Confiance du modele : {confidence * 100:.2f} %",
                font,
                8
            )

            ambiguities = self._safe_list(
                item.get("ambiguities")
            )

            if ambiguities:

                pdf.set_font(font, "B", 9)
                pdf.set_text_color(170, 100, 30)

                pdf.cell(
                    0,
                    6,
                    "Ambiguites detectees :",
                    ln=True
                )

                for ambiguity in ambiguities:

                    if not isinstance(ambiguity, dict):
                        continue

                    self._paragraph(
                        pdf,
                        (
                            f"Terme : {ambiguity.get('term', '')}. "
                            f"{ambiguity.get('suggestion', '')}"
                        ),
                        font,
                        8
                    )

            pdf.ln(3)

    # --------------------------------------------------------
    # ANALYSE DES AMBIGUITES
    # --------------------------------------------------------

    def _add_ambiguities(self, pdf, result, font):

        pdf.add_page()

        self._section_title(
            pdf,
            "2. Analyse des ambiguïtés",
            font
        )

        found = False

        requirements = self._safe_list(
            result.get("requirements")
        )

        for index, item in enumerate(requirements, start=1):

            if not isinstance(item, dict):
                continue

            ambiguities = self._safe_list(
                item.get("ambiguities")
            )

            for ambiguity in ambiguities:

                if not isinstance(ambiguity, dict):
                    continue

                found = True

                self._paragraph(
                    pdf,
                    f"Exigence {index} : {item.get('requirement', '')}",
                    font
                )

                self._paragraph(
                    pdf,
                    f"Terme ambigu : {ambiguity.get('term', '')}",
                    font
                )

                self._paragraph(
                    pdf,
                    f"Probleme : {ambiguity.get('problem', '')}",
                    font
                )

                self._paragraph(
                    pdf,
                    f"Suggestion : {ambiguity.get('suggestion', '')}",
                    font
                )

                pdf.ln(3)

        if not found:
            self._paragraph(
                pdf,
                "Aucune ambiguite connue n'a ete detectee.",
                font
            )

    # --------------------------------------------------------
    # COMPARAISON DES ARCHITECTURES
    # --------------------------------------------------------

    def _add_architecture_comparison(self, pdf, result, font):

        pdf.add_page()

        self._section_title(
            pdf,
            "3. Comparaison des architectures",
            font
        )

        ranking = self._safe_list(
            result.get("ranking")
        )

        if not ranking:
            self._paragraph(
                pdf,
                "Aucune comparaison architecturale disponible.",
                font
            )

        for index, architecture in enumerate(ranking, start=1):

            if not isinstance(architecture, dict):
                continue

            score = self._safe_number(
                architecture.get("score", 0)
            )

            percentage = self._safe_number(
                architecture.get("percentage", 0)
            )

            name = architecture.get("name", "")

            pdf.set_font(font, "B", 10)
            pdf.set_text_color(35, 75, 125)

            pdf.multi_cell(
                0,
                7,
                self._text(
                    (
                        f"{index}. {name} "
                        f"- Score : {score:.2f} "
                        f"({percentage:.2f} %)"
                    )
                )
            )

            self._paragraph(
                pdf,
                architecture.get("description", ""),
                font,
                9
            )

            pdf.ln(2)

        recommendation = self._safe_dict(
            result.get("recommendation")
        )

        self._section_title(
            pdf,
            "4. Justification de la recommandation",
            font
        )

        self._paragraph(
            pdf,
            recommendation.get("description", ""),
            font
        )

        for title, key in [
            ("Composants proposes", "components"),
            ("Avantages", "advantages"),
            ("Limitations", "limitations")
        ]:

            pdf.set_font(font, "B", 10)
            pdf.set_text_color(35, 75, 125)

            pdf.cell(
                0,
                7,
                self._text(title),
                ln=True
            )

            self._bullet_list(
                pdf,
                recommendation.get(key, []),
                font
            )

            pdf.ln(3)

    # --------------------------------------------------------
    # DIAGRAMME ARCHITECTURAL
    # --------------------------------------------------------

    def _add_diagram(self, pdf, result, font):

        pdf.add_page()

        self._section_title(
            pdf,
            "5. Diagramme architectural",
            font
        )

        self._paragraph(
            pdf,
            "Code Mermaid genere par le moteur architectural :",
            font
        )

        diagram = result.get("diagram", "")

        if isinstance(diagram, dict):
            diagram = diagram.get("code", "")

        if not diagram:
            self._paragraph(
                pdf,
                "Aucun diagramme architectural disponible.",
                font
            )
            return

        pdf.set_font(font, "", 8)
        pdf.set_text_color(40, 50, 65)

        for line in str(diagram).splitlines():

            if pdf.get_y() > 265:
                pdf.add_page()

            pdf.multi_cell(
                0,
                5,
                self._text(line)
            )

    # --------------------------------------------------------
    # EXPORT PDF - FPDF2 2.9.0
    # --------------------------------------------------------

    @staticmethod
    def _export_pdf(pdf):
        """Exporte le PDF en bytes avec l'API actuelle de fpdf2."""

        output = pdf.output()

        if isinstance(output, (bytes, bytearray)):
            content = bytes(output)

        elif isinstance(output, str):
            content = output.encode("latin-1")

        else:
            raise RuntimeError(
                f"Format de sortie PDF non reconnu : {type(output)}"
            )

        if not content.startswith(b"%PDF"):
            raise RuntimeError(
                "Le contenu genere n'est pas un fichier PDF valide."
            )

        return content

    # --------------------------------------------------------
    # GENERATION COMPLETE
    # --------------------------------------------------------

    def generate_report(self, result: dict) -> bytes:
        """Génère et retourne le rapport PDF."""

        if not isinstance(result, dict):
            raise ValueError(
                "Les resultats d'analyse sont invalides."
            )

        pdf = ArchitectureReport()

        font = self._configure_fonts(pdf)

        pdf.set_auto_page_break(
            auto=True,
            margin=18
        )

        pdf.set_title(
            "Rapport d'analyse architecturale"
        )

        pdf.set_author(
            "Intelligent Software Architect Agent"
        )

        pdf.set_subject(
            "Classification et recommandation architecturale"
        )

        # 1. Couverture
        self._add_cover(
            pdf,
            result,
            font
        )

        # 2. Classification FR/NFR
        self._add_requirements(
            pdf,
            result,
            font
        )

        # 3. Analyse des ambiguïtés
        self._add_ambiguities(
            pdf,
            result,
            font
        )

        # 4. Comparaison architecturale
        self._add_architecture_comparison(
            pdf,
            result,
            font
        )

        # 5. Diagramme architectural
        self._add_diagram(
            pdf,
            result,
            font
        )

        # Export final
        return self._export_pdf(pdf)


# ============================================================
# INSTANCE DU SERVICE
# ============================================================

report_service = ReportService()


def generate_report(result: dict) -> bytes:
    """Fonction appelée par l'API FastAPI."""

    try:
        return report_service.generate_report(result)

    except Exception:
        logger.exception(
            "Erreur pendant la génération du rapport PDF."
        )
        raise
