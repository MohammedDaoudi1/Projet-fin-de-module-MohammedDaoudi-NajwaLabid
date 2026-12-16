import os
from datetime import datetime
from typing import Any
from fpdf import FPDF
from backend.services.llm_service import CRITERIA_KEYS


def _sanitize_latin1(text: str) -> str:
    """Fallback sanitizer when only core Latin-1 PDF fonts are available."""
    replacements = {
        "\u2019": "'",
        "\u2018": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u2026": "...",
        "\u0153": "oe",
        "\u0152": "OE",
        "\u20ac": "EUR",
        "\u2022": "-",
        "\u00a0": " ",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


class ArchitectReportPDF(FPDF):
    """Custom PDF builder for Agent Architecte Logiciel reports."""

    def __init__(self):
        super().__init__()
        self.use_unicode = False
        arial_regular = r"C:\Windows\Fonts\arial.ttf"
        arial_bold = r"C:\Windows\Fonts\arialbd.ttf"
        consolas = r"C:\Windows\Fonts\consola.ttf"

        if os.path.exists(arial_regular) and os.path.exists(arial_bold):
            self.add_font("AppFont", "", arial_regular)
            self.add_font("AppFont", "B", arial_bold)
            self.font_family_main = "AppFont"
            self.use_unicode = True
        else:
            self.font_family_main = "Helvetica"

        if os.path.exists(consolas):
            self.add_font("MonoFont", "", consolas)
            self.font_family_mono = "MonoFont"
        else:
            self.font_family_mono = "Courier"

        self.set_auto_page_break(auto=True, margin=18)

    def safe(self, text: Any) -> str:
        s = str(text or "")
        return s if self.use_unicode else _sanitize_latin1(s)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font(self.font_family_main, "B", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, self.safe("Agent Architecte Logiciel - Rapport d'Architecture"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(226, 232, 240)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-14)
        self.set_font(self.font_family_main, "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, self.safe(f"Page {self.page_no()}"), align="C")

    def section_title(self, number: int, title: str):
        self.ln(4)
        self.set_font(self.font_family_main, "B", 13)
        self.set_text_color(30, 58, 138)
        self.cell(0, 9, self.safe(f"{number}. {title}"), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 58, 138)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)
        self.set_text_color(30, 41, 59)

    def body_text(self, text: str):
        self.set_x(self.l_margin)
        self.set_font(self.font_family_main, "", 10)
        self.multi_cell(self.epw, 5.5, self.safe(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def bullet_list(self, items: list[str], empty_msg: str = "Aucun élément."):
        self.set_font(self.font_family_main, "", 10)
        if not items:
            self.set_x(self.l_margin)
            self.multi_cell(self.epw, 5.5, self.safe(empty_msg), new_x="LMARGIN", new_y="NEXT")
            self.ln(2)
            return
        for item in items:
            self.set_x(self.l_margin)
            self.multi_cell(self.epw, 5.5, self.safe(f"  - {item}"), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)


def generate_pdf_report(payload: dict[str, Any]) -> bytes:
    """Generate a professional 9-section PDF report and return raw PDF bytes."""
    pdf = ArchitectReportPDF()
    pdf.add_page()

    project_name = payload.get("project_name") or "Projet Logiciel"
    filename = payload.get("filename") or "Cahier des charges"
    extracted_text = payload.get("extracted_text") or ""
    requirements = payload.get("requirements") or []
    statistics = payload.get("statistics") or {}
    analysis = payload.get("architecture_analysis") or {}
    diagrams = payload.get("diagrams") or {}

    fr_list = [r["requirement"] for r in requirements if r.get("classification") == "FR"]
    nfr_list = [r["requirement"] for r in requirements if r.get("classification") == "NFR"]

    # Cover / Header banner
    pdf.set_fill_color(30, 58, 138)
    pdf.rect(10, 12, 190, 34, style="F")
    pdf.set_xy(15, 17)
    pdf.set_font(pdf.font_family_main, "B", 17)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, pdf.safe("Rapport d'Analyse et Conception Architecturale"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(15)
    pdf.set_font(pdf.font_family_main, "", 11)
    pdf.cell(0, 7, pdf.safe(f"Projet : {project_name}  |  Source : {filename}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(15)
    pdf.set_font(pdf.font_family_main, "", 9)
    pdf.cell(0, 6, pdf.safe(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} par Agent Architecte Logiciel"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_text_color(30, 41, 59)

    # 1. Présentation du projet
    pdf.section_title(1, "Présentation du projet")
    pdf.body_text(
        f"Ce rapport présente les résultats de l'analyse automatisée du cahier des charges « {filename} » "
        "réalisée à l'aide de l'Agent Architecte Logiciel. La démarche combine un modèle de Machine Learning "
        "(TF-IDF + Régression Logistique) pour la classification des exigences (FR/NFR) et notre modèle neuronal "
        "ArchTransformerNet-v1 (PyTorch entraîné from scratch) pour l'évaluation comparative des architectures logicielles."
    )

    # 2. Résumé du cahier des charges
    pdf.section_title(2, "Résumé du cahier des charges")
    summary = analysis.get("project_summary") or (
        extracted_text[:800] + ("..." if len(extracted_text) > 800 else "")
        if extracted_text
        else "Aucun résumé disponible."
    )
    pdf.body_text(summary)

    # 3. Liste des exigences fonctionnelles
    pdf.section_title(3, f"Liste des exigences fonctionnelles ({len(fr_list)})")
    pdf.bullet_list(fr_list, "Aucune exigence fonctionnelle identifiée.")

    # 4. Liste des exigences non fonctionnelles
    pdf.section_title(4, f"Liste des exigences non fonctionnelles ({len(nfr_list)})")
    pdf.bullet_list(nfr_list, "Aucune exigence non fonctionnelle identifiée.")

    # 5. Statistiques de classification
    pdf.section_title(5, "Statistiques de classification")
    total = statistics.get("total", len(requirements))
    fr_count = statistics.get("fr_count", len(fr_list))
    nfr_count = statistics.get("nfr_count", len(nfr_list))
    fr_pct = statistics.get("fr_percentage", round((fr_count / total) * 100, 2) if total else 0.0)
    nfr_pct = statistics.get("nfr_percentage", round((nfr_count / total) * 100, 2) if total else 0.0)

    pdf.set_font(pdf.font_family_main, "B", 10)
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(70, 8, pdf.safe("Catégorie"), border=1, fill=True)
    pdf.cell(60, 8, pdf.safe("Nombre"), border=1, fill=True, align="C")
    pdf.cell(60, 8, pdf.safe("Pourcentage"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(pdf.font_family_main, "", 10)
    for label, count, pct in [
        ("Exigences Fonctionnelles (FR)", fr_count, f"{fr_pct}%"),
        ("Exigences Non Fonctionnelles (NFR)", nfr_count, f"{nfr_pct}%"),
        ("Total", total, "100%"),
    ]:
        pdf.cell(70, 8, pdf.safe(label), border=1)
        pdf.cell(60, 8, pdf.safe(str(count)), border=1, align="C")
        pdf.cell(60, 8, pdf.safe(pct), border=1, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 6. Comparaison des architectures
    pdf.section_title(6, "Comparaison des architectures")
    architectures = analysis.get("architectures") or []
    if architectures:
        # Comparison score table
        pdf.set_font(pdf.font_family_main, "B", 9)
        pdf.set_fill_color(241, 245, 249)
        pdf.cell(64, 8, pdf.safe("Critère (Note / 5)"), border=1, fill=True)
        for arch in architectures[:3]:
            pdf.cell(42, 8, pdf.safe(arch.get("name", "")), border=1, fill=True, align="C")
        pdf.ln()

        pdf.set_font(pdf.font_family_main, "", 9)
        for key, label in CRITERIA_KEYS:
            pdf.cell(64, 7, pdf.safe(label), border=1)
            for arch in architectures[:3]:
                score = arch.get("scores", {}).get(key, "-")
                pdf.cell(42, 7, pdf.safe(f"{score} / 5"), border=1, align="C")
            pdf.ln()
        pdf.ln(3)

        for arch in architectures:
            pdf.set_font(pdf.font_family_main, "B", 11)
            pdf.cell(0, 7, pdf.safe(f"Architecture {arch.get('name', '')}"), new_x="LMARGIN", new_y="NEXT")
            pdf.body_text(arch.get("description", ""))
            pdf.set_font(pdf.font_family_main, "B", 10)
            pdf.cell(0, 6, pdf.safe("Avantages :"), new_x="LMARGIN", new_y="NEXT")
            pdf.bullet_list(arch.get("avantages", []))
            pdf.set_font(pdf.font_family_main, "B", 10)
            pdf.cell(0, 6, pdf.safe("Inconvénients :"), new_x="LMARGIN", new_y="NEXT")
            pdf.bullet_list(arch.get("inconvenients", []))
            pdf.set_font(pdf.font_family_main, "B", 10)
            pdf.cell(0, 6, pdf.safe("Risques :"), new_x="LMARGIN", new_y="NEXT")
            pdf.bullet_list(arch.get("risques", []))
            pdf.set_font(pdf.font_family_main, "B", 10)
            pdf.cell(0, 6, pdf.safe("Justification :"), new_x="LMARGIN", new_y="NEXT")
            pdf.body_text(arch.get("justification", ""))
    else:
        pdf.body_text("Aucune comparaison d'architecture disponible.")

    # 7. Architecture recommandée et justification
    pdf.section_title(7, "Architecture recommandée et justification")
    rec = analysis.get("recommended_architecture") or {}
    pdf.set_font(pdf.font_family_main, "B", 11)
    pdf.cell(0, 7, pdf.safe(f"Choix recommandé : {rec.get('name', 'Non défini')}"), new_x="LMARGIN", new_y="NEXT")
    pdf.body_text(rec.get("justification") or "Aucune justification fournie.")

    techs = rec.get("technologies") or []
    if techs:
        pdf.set_font(pdf.font_family_main, "B", 10)
        pdf.cell(0, 6, pdf.safe("Technologies recommandées :"), new_x="LMARGIN", new_y="NEXT")
        pdf.bullet_list(techs)

    hypotheses = analysis.get("hypotheses") or []
    if hypotheses:
        pdf.set_font(pdf.font_family_main, "B", 10)
        pdf.cell(0, 6, pdf.safe("Hypothèses identifiées :"), new_x="LMARGIN", new_y="NEXT")
        pdf.bullet_list(hypotheses)

    missing = analysis.get("informations_manquantes") or []
    if missing:
        pdf.set_font(pdf.font_family_main, "B", 10)
        pdf.cell(0, 6, pdf.safe("Informations manquantes dans le cahier des charges :"), new_x="LMARGIN", new_y="NEXT")
        pdf.bullet_list(missing)

    # 8. Diagrammes générés
    pdf.section_title(8, "Diagrammes générés (Mermaid)")
    diagram_labels = [
        ("global_architecture", "Diagramme d'architecture globale"),
        ("component_diagram", "Diagramme de composants"),
        ("deployment_diagram", "Diagramme de déploiement"),
    ]
    if any(diagrams.get(k) for k, _ in diagram_labels):
        for key, label in diagram_labels:
            code = diagrams.get(key)
            if not code:
                continue
            pdf.set_font(pdf.font_family_main, "B", 10)
            pdf.cell(0, 7, pdf.safe(label), new_x="LMARGIN", new_y="NEXT")
            pdf.set_x(pdf.l_margin)
            pdf.set_font(pdf.font_family_mono, "", 8)
            pdf.set_fill_color(248, 250, 252)
            pdf.multi_cell(pdf.epw, 4.5, pdf.safe(code), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
    else:
        pdf.body_text("Aucun diagramme généré pour le moment.")

    # 9. Conclusion
    pdf.section_title(9, "Conclusion")
    cond = rec.get("conditions_changement")
    conclusion_text = (
        f"L'analyse des {total} exigences ({fr_count} FR et {nfr_count} NFR) oriente le projet vers "
        f"une architecture {rec.get('name', 'adaptée')}. "
    )
    if cond:
        conclusion_text += f"Cette recommandation pourrait évoluer si : {cond}"
    else:
        conclusion_text += (
            "Il est recommandé de valider les hypothèses et les informations manquantes avec les parties prenantes "
            "avant le démarrage de l'implémentation."
        )
    pdf.body_text(conclusion_text)

    return bytes(pdf.output())
