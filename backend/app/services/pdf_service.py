"""PDF-Bericht mit PyMuPDF."""

from __future__ import annotations

from datetime import datetime

import pymupdf as fitz

from app.schemas import AIActResult, AssessmentInput
from app.services.legal_sources import CLASSIFICATION_SOURCES, EXPLORER_URL

NAVY = (0 / 255, 51 / 255, 102 / 255)
DARK = (0.15, 0.15, 0.15)
GRAY = (0.35, 0.35, 0.35)
BANNER_BG = {
    "Verboten": (0.80, 0.86, 0.92),
    "Hochrisiko": (0.86, 0.91, 0.96),
    "Transparenzpflicht": (0.90, 0.94, 0.98),
}


def _bool_label(value: bool) -> str:
    return "Ja" if value else "Nein"


def _wrap_insert(page: fitz.Page, rect: fitz.Rect, text: str, fontsize: float = 10, color=DARK) -> float:
    """Insert text and return the bottom y used."""
    used = page.insert_textbox(rect, text, fontsize=fontsize, fontname="helv", color=color, align=fitz.TEXT_ALIGN_LEFT)
    # insert_textbox returns unused height (negative if overflow). Approximate next y.
    if used < 0:
        # overflow: force single-line fallback truncated
        page.insert_text((rect.x0, rect.y0 + fontsize), text[:200], fontsize=fontsize, fontname="helv", color=color)
        return rect.y0 + fontsize + 6
    # Estimate lines
    approx_lines = max(1, int(len(text) / 90) + 1)
    return rect.y0 + approx_lines * (fontsize + 3) + 4


def generate_pdf_report(assessment: AssessmentInput, result: AIActResult) -> bytes:
    if not (assessment.abschliessende_beurteilung or "").strip() or not (assessment.abschliessende_massnahmen or "").strip():
        raise ValueError(
            "Pflichtfelder fehlen: abschließende Beurteilung und Maßnahmen müssen vor dem PDF-Export ausgefüllt sein."
        )

    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4
    y = 50.0
    margin = 50.0
    width = 595 - 2 * margin

    def ensure_space(needed: float = 80) -> None:
        nonlocal page, y
        if y + needed > 800:
            page = doc.new_page(width=595, height=842)
            y = 50.0

    def heading(text: str, size: float = 14) -> None:
        nonlocal y
        ensure_space(30)
        page.insert_text((margin, y), text, fontsize=size, fontname="helv", color=NAVY)
        y += size + 10

    def para(label: str | None, text: str, size: float = 10) -> None:
        nonlocal y
        ensure_space(40)
        if label:
            page.insert_text((margin, y), label, fontsize=size, fontname="helv", color=DARK)
            y += size + 4
        rect = fitz.Rect(margin, y, margin + width, y + 120)
        y = _wrap_insert(page, rect, text or "-", fontsize=size) + 6

    # Title
    page.insert_text((margin, y), f"KI-Risikoeinschaetzung: {assessment.projektname}", fontsize=16, fontname="helv", color=NAVY)
    y += 24
    page.insert_text((margin, y), f"Fachbereich: {assessment.fachbereich or '-'}", fontsize=10, fontname="helv", color=GRAY)
    y += 14
    page.insert_text((margin, y), f"Erstellt am: {datetime.now().strftime('%d.%m.%Y %H:%M')}", fontsize=10, fontname="helv", color=GRAY)
    y += 24

    heading("1. Einstufung nach EU AI Act")
    bg = BANNER_BG.get(result.classification, (0.94, 0.96, 0.98))
    banner = fitz.Rect(margin, y, margin + width, y + 28)
    page.draw_rect(banner, color=NAVY, fill=bg, width=0.5)
    page.insert_text((margin + 8, y + 18), f"Ermitteltes Risikoniveau: {result.classification}", fontsize=11, fontname="helv", color=NAVY)
    y += 40
    para("Begruendung:", result.reasoning)

    heading("2. Projektdetails")
    para("Geschaeftszweck:", assessment.zweck)
    para("Technische Funktionsweise:", assessment.funktionsweise)
    para("Nutzungsart:", assessment.nutzungsart)

    heading("3. Erforderliche Massnahmen")
    if result.requirements:
        for req in result.requirements:
            para(None, f"- {req}")
    else:
        para(None, "Keine spezifischen Massnahmen definiert.")

    heading("4. Abschliessende Beurteilung (Fachbereich)")
    para("Begruendung:", assessment.abschliessende_beurteilung)
    para("Geplante bzw. erforderliche Massnahmen:", assessment.abschliessende_massnahmen)

    if result.transparency_requirements:
        heading("5. Spezifische Kennzeichnungsvorgaben (Art. 50 KI-VO)")
        for idx, t in enumerate(result.transparency_requirements, 1):
            para(f"Typ {idx}: {t.category}", t.requirement)
            if t.placement:
                para("Platzierung:", t.placement)
            if t.wording_suggestion:
                para("Formulierungshilfe:", t.wording_suggestion)

    heading("6. Protokoll der Wizard-Eingaben")
    protocol = [
        ("Betreiberrolle geplant", assessment.ai_role_betreiber),
        ("Maschinengestuetzt", assessment.ai_is_machine_based),
        ("Inferencing", assessment.ai_is_inferencing),
        ("Ausnahme Forschung/Militaer", assessment.ai_exemption_research_or_military),
        ("Unterschwellige Beeinflussung", assessment.ai_subliminal_harmful),
        ("Ausnutzung Vulnerabilitaet", assessment.ai_exploits_vulnerability),
        ("Social Scoring", assessment.ai_social_scoring),
        ("Biometrische Identifizierung", assessment.ai_biometric_identification),
        ("Sicherheitskomponente", assessment.ai_sicherheitskomponente),
        ("Konformitaetsbewertung", assessment.ai_konformitaetsbewertung),
        ("EU-Datenbank gelistet", assessment.ai_eu_datenbank_gelistet),
        ("Anhang III Biometrie", assessment.ai_area_biometry),
        ("Anhang III kritische Infra", assessment.ai_area_critical),
        ("Anhang III Bildung", assessment.ai_area_education),
        ("Anhang III Beschaeftigung", assessment.ai_area_employment),
        ("Anhang III oeff. Dienste", assessment.ai_area_public_services),
        ("Anhang III Strafverfolgung", assessment.ai_area_law_enforcement),
        ("Anhang III Migration", assessment.ai_area_migration),
        ("Anhang III Justiz", assessment.ai_area_justice),
        ("Eng begrenzte Hilfsaufgabe", assessment.ai_is_narrow_auxiliary_task),
        ("Nutzerinteraktion", assessment.ai_nutzer_interaktion),
        ("Emotionserkennung/Kategorisierung", assessment.ai_emotionserkennung_kategorisierung),
        ("Deepfake", assessment.ai_deepfake),
        ("Texte oeff. Interesse", assessment.ai_texte_oeffentliches_interesse),
        ("Menschliche Redaktionshoheit", assessment.ai_menschliche_redaktionshoheit),
        ("GPAI", assessment.ai_gpai),
    ]
    for label, value in protocol:
        ensure_space(18)
        page.insert_text((margin, y), f"{label}: {_bool_label(value)}", fontsize=9, fontname="helv", color=DARK)
        y += 14
    ensure_space(18)
    page.insert_text((margin, y), f"GPAI FLOPS: {assessment.ai_gpai_flops}", fontsize=9, fontname="helv", color=DARK)
    y += 20

    heading("7. Rechtsquellen")
    sources = CLASSIFICATION_SOURCES.get(result.classification, [("AI Act Explorer", EXPLORER_URL)])
    for label, url in sources:
        para(None, f"- {label}: {url}")
    para(None, f"- EU KI-VO Explorer: {EXPLORER_URL}")

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes
