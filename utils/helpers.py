"""
Hilfsfunktionen und Utilities für die KI-Compliance-App.

Dieses Modul enthält:
- Session State Management
- Gemeinsame UI-Komponenten
- Validierungsfunktionen
- Datenformatierung
- Persistierung (Speichern/Laden)
- PDF-Export
"""

import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path
from logic.models import AssessmentState


# ============================================================================
# VERZEICHNISE & KONFIGURATION
# ============================================================================

ASSESSMENTS_DIR = Path("assessments")
"""Verzeichnis, in dem Assessments gespeichert werden"""

ASSESSMENTS_DIR.mkdir(exist_ok=True)
"""Stelle sicher, dass das Verzeichnis existiert"""


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state() -> None:
    """
    Initialisiert alle Session State Variablen mit Default-Werten.
    
    Sollte am Anfang von app.py aufgerufen werden.
    """
    
    # Page Navigation
    if "page" not in st.session_state:
        st.session_state.page = "dashboard"
    
    # Assessment-Daten
    if "assessment" not in st.session_state:
        st.session_state.assessment = AssessmentState()
    
    # Wizard-Fortschritt
    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 0
    
    # Bewertungsergebnisse
    if "assessment_completed" not in st.session_state:
        st.session_state.assessment_completed = False
    
    if "ai_act_result" not in st.session_state:
        st.session_state.ai_act_result = None
    
    if "dsgvo_result" not in st.session_state:
        st.session_state.dsgvo_result = None


# ============================================================================
# VALIDIERUNGSFUNKTIONEN
# ============================================================================

def validate_assessment_state(assessment: AssessmentState) -> tuple[bool, str]:
    """
    Validiert einen AssessmentState auf Vollständigkeit.
    
    Args:
        assessment: Der zu validierende AssessmentState
    
    Returns:
        (is_valid: bool, message: str)
        - is_valid: True wenn alle erforderlichen Felder gefüllt sind
        - message: Fehlermeldung (falls is_valid=False) oder Erfolg-Message
    """
    
    # Pflichtfelder
    if not assessment.projektname or assessment.projektname.strip() == "":
        return False, "Projektname ist erforderlich"
    
    if not assessment.zweck or assessment.zweck.strip() == "":
        return False, "Zweck ist erforderlich"
    
    # Warnung bei leeren optionalen Feldern (Fachbereich, Funktionsweise)
    if not assessment.fachbereich or not assessment.funktionsweise:
        return (
            True,
            "⚠️ Warnung: Einige Felder sind leer. Ergebnisse könnten ungenauer sein."
        )
    
    return True, "✅ Assessment ist vollständig und gültig"


def validate_non_empty_string(value: str, field_name: str) -> bool:
    """Prüft, ob ein String nicht leer ist."""
    if not value or value.strip() == "":
        st.error(f"❌ {field_name} darf nicht leer sein")
        return False
    return True


# ============================================================================
# FORMATIERUNGSFUNKTIONEN
# ============================================================================

def format_classification_badge(classification: str) -> str:
    """
    Formatiert eine AI-Act-Klassifizierung als farbigen Badge.
    
    Args:
        classification: Eine der: "Verboten", "Hochrisiko", "Transparenzpflicht", "Minimales Risiko"
    
    Returns:
        String mit Emoji und Klassifizierung
    """
    badges = {
        "Verboten": "🚫 Verboten",
        "Hochrisiko": "⚠️ Hochrisiko",
        "Transparenzpflicht": "📢 Transparenzpflicht",
        "Minimales Risiko": "✅ Minimales Risiko",
    }
    return badges.get(classification, classification)


def format_risk_level_badge(risk_level: str) -> str:
    """
    Formatiert ein DSGVO-Risikolevel als farbigen Badge.
    
    Args:
        risk_level: Einer von: "Hoch", "Mittel", "Niedrig"
    
    Returns:
        String mit Emoji und Risikolevel
    """
    badges = {
        "Hoch": "🔴 Hoch",
        "Mittel": "🟡 Mittel",
        "Niedrig": "🟢 Niedrig",
    }
    return badges.get(risk_level, risk_level)


def shorten_text(text: str, max_length: int = 100) -> str:
    """
    Kürzt einen Text auf max_length Zeichen und fügt "..." hinzu.
    
    Args:
        text: Der zu kürzende Text
        max_length: Maximale Länge (default: 100)
    
    Returns:
        Gekürzter Text (falls länger) oder Original
    """
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


# ============================================================================
# UI-HILFSFUNKTIONEN
# ============================================================================

def show_metric_card(label: str, value: str, icon: str = "ℹ️") -> None:
    """
    Zeigt eine Metrik-Karte in der Sidebar oder im Main-Bereich.
    
    Args:
        label: Beschriftung
        value: Der Wert
        icon: Optional ein Emoji-Icon
    """
    st.metric(label=f"{icon} {label}", value=value)


def show_info_box(title: str, content: str, icon: str = "ℹ️") -> None:
    """Zeigt eine Info-Box."""
    st.info(f"**{icon} {title}**\n\n{content}")


def show_warning_box(title: str, content: str) -> None:
    """Zeigt eine Warn-Box."""
    st.warning(f"**⚠️ {title}**\n\n{content}")


def show_error_box(title: str, content: str) -> None:
    """Zeigt eine Fehler-Box."""
    st.error(f"**❌ {title}**\n\n{content}")


def show_success_box(title: str, content: str) -> None:
    """Zeigt eine Erfolgs-Box."""
    st.success(f"**✅ {title}**\n\n{content}")


# ============================================================================
# PERSISTIERUNG - SPEICHERN & LADEN
# ============================================================================

def save_assessment(assessment: AssessmentState, ai_act_result, dsgvo_result) -> str:
    """
    Speichert ein Assessment-Ergebnis als JSON-Datei.
    
    Args:
        assessment: AssessmentState-Objekt
        ai_act_result: AIActResult-Objekt
        dsgvo_result: DSGVOResult-Objekt
    
    Returns:
        Pfad der gespeicherten Datei
    
    Raises:
        Exception: Falls speichern fehlschlägt
    """
    
    # Generiere eindeutigen Dateinamen basierend auf Zeit
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = assessment.projektname.replace(" ", "_").replace("/", "_")[:30]
    filename = f"{timestamp}_{safe_name}.json"
    filepath = ASSESSMENTS_DIR / filename
    
    # Daten zusammenstellen
    assessment_data = {
        "timestamp": datetime.now().isoformat(),
        "assessment": assessment_to_dict(assessment),
        "ai_act_result": {
            "classification": ai_act_result.classification,
            "reasoning": ai_act_result.reasoning,
            "requirements": ai_act_result.requirements,
            "risk_class": ai_act_result.risk_class.name if hasattr(ai_act_result, 'risk_class') else None,
            "transparency_requirements": [
                {"category": t.category, "requirement": t.requirement, "mandatory": t.mandatory}
                for t in getattr(ai_act_result, 'transparency_requirements', [])
            ],
        },
        "dsgvo_result": {
            "risk_level": dsgvo_result.risk_level,
            "requires_dsfa": dsgvo_result.requires_dsfa,
            "findings": dsgvo_result.findings,
        }
    }
    
    # Speichern
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(assessment_data, f, ensure_ascii=False, indent=2)
        return str(filepath)
    except Exception as e:
        raise Exception(f"Fehler beim Speichern: {e}")


def load_assessment(filepath: str) -> dict:
    """
    Lädt ein gespeichertes Assessment aus einer JSON-Datei.
    
    Args:
        filepath: Pfad zur JSON-Datei
    
    Returns:
        Dictionary mit Assessment-Daten
    
    Raises:
        Exception: Falls laden fehlschlägt
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise Exception(f"Fehler beim Laden: {e}")


def load_all_assessments() -> list:
    """
    Lädt alle gespeicherten Assessments aus dem assessments/ Verzeichnis.
    
    Returns:
        Liste von Dictionaries mit Assessment-Metadaten
        Sortiert nach neustem zuerst
    """
    assessments = []
    
    if not ASSESSMENTS_DIR.exists():
        return []
    
    # Lade alle JSON-Dateien
    for filepath in sorted(ASSESSMENTS_DIR.glob("*.json"), reverse=True):
        try:
            data = load_assessment(str(filepath))
            assessment_meta = {
                "filepath": str(filepath),
                "timestamp": data.get("timestamp", ""),
                "projektname": data.get("assessment", {}).get("projektname", "Unbekannt"),
                "classification": data.get("ai_act_result", {}).get("classification", "—"),
                "risk_level": data.get("dsgvo_result", {}).get("risk_level", "—"),
            }
            assessments.append(assessment_meta)
        except Exception:
            # Überspringe defekte Dateien
            continue
    
    return assessments


def delete_assessment(filepath: str) -> bool:
    """
    Löscht ein gespeichertes Assessment.
    
    Args:
        filepath: Pfad zur zu löschenden Datei
    
    Returns:
        True wenn erfolgreich, False sonst
    """
    try:
        path = Path(filepath)
        if path.exists():
            path.unlink()
            return True
        return False
    except Exception:
        return False


# ============================================================================
# PDF-EXPORT
# ============================================================================

def generate_pdf_report(assessment: AssessmentState, ai_act_result, dsgvo_result) -> bytes:
    """
    Generiert einen PDF-Report mit den Bewertungsergebnissen.
    
    Args:
        assessment: AssessmentState-Objekt
        ai_act_result: AIActResult-Objekt
        dsgvo_result: DSGVOResult-Objekt
    
    Returns:
        PDF als bytes (für st.download_button)
    
    Hinweis: Nutzt fpdf2 library
    """
    
    try:
        from fpdf import FPDF
    except ImportError:
        raise ImportError(
            "fpdf2 ist nicht installiert. "
            "Bitte installieren Sie mit: pip install fpdf2"
        )
    
    # Sanitize texts to replace unsupported characters
    assessment.projektname = assessment.projektname.replace("•", "-")
    assessment.fachbereich = assessment.fachbereich.replace("•", "-")
    assessment.zweck = assessment.zweck.replace("•", "-")
    
    ai_act_result.classification = ai_act_result.classification.replace("•", "-")
    ai_act_result.reasoning = ai_act_result.reasoning.replace("•", "-")
    ai_act_result.requirements = [req.replace("•", "-") for req in ai_act_result.requirements]
    if hasattr(ai_act_result, 'transparency_requirements') and ai_act_result.transparency_requirements:
        for t in ai_act_result.transparency_requirements:
            if isinstance(t, dict):
                t['category'] = t['category'].replace("•", "-")
                t['requirement'] = t['requirement'].replace("•", "-")
            else:
                t.category = t.category.replace("•", "-")
                t.requirement = t.requirement.replace("•", "-")
    
    dsgvo_result.risk_level = dsgvo_result.risk_level.replace("•", "-")
    dsgvo_result.findings = [finding.replace("•", "-") for finding in dsgvo_result.findings]
    
    # Erstelle PDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=10)
    pdf.add_page()
    
    # === HEADER ===
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(pdf.w - 20, 15, "KI-Compliance-Assessment Report", align="C", ln=1)
    
    pdf.set_font("Helvetica", "", 10)
    timestamp = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    pdf.cell(pdf.w - 20, 5, f"Erstellt: {timestamp}", align="C", ln=1)
    pdf.ln(5)
    
    # === BASISDATEN ===
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. Systeminformationen", ln=1)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, f"Projektname: {assessment.projektname}", ln=1)
    
    pdf.cell(0, 5, f"Fachbereich: {assessment.fachbereich}", ln=1)
    
    pdf.cell(0, 5, f"Zweck: {assessment.zweck}", ln=1)
    
    pdf.ln(3)
    
    # === EU AI ACT ===
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. EU AI Act - Klassifizierung", ln=1)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, f"Klasse: {ai_act_result.classification}", ln=1)
    
    pdf.cell(0, 5, "Begründung:", ln=1)
    pdf.multi_cell(pdf.w - 20, 10, ai_act_result.reasoning)
    
    if ai_act_result.requirements:
        pdf.cell(0, 5, "Anforderungen:", ln=1)
        for req in ai_act_result.requirements:
            pdf.set_x(pdf.get_x() + 5)
            pdf.multi_cell(pdf.w - 25, 10, f"- {req}")
    
    # Transparenzpflichten
    if getattr(ai_act_result, 'transparency_requirements', None):
        pdf.cell(0, 5, "Transparenzpflichten:", ln=1)
        for t in ai_act_result.transparency_requirements:
            category = t.get('category', getattr(t, 'category', ''))
            requirement = t.get('requirement', getattr(t, 'requirement', ''))
            pdf.set_x(pdf.get_x() + 5)
            pdf.multi_cell(pdf.w - 25, 10, f"- {category}: {requirement}")
    
    pdf.ln(3)
    
    # === DSGVO ===
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3. DSGVO - Risikoanalyse", ln=1)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, f"Risikolevel: {dsgvo_result.risk_level}", ln=1)
    
    dsfa_text = "Ja" if dsgvo_result.requires_dsfa else "Nein"
    pdf.cell(0, 5, f"DSFA erforderlich: {dsfa_text}", ln=1)
    
    if dsgvo_result.findings:
        pdf.cell(0, 5, "Erkenntnisse:", ln=1)
        for finding in dsgvo_result.findings:
            pdf.set_x(pdf.get_x() + 5)
            pdf.multi_cell(pdf.w - 25, 10, f"- {finding}")
    
    pdf.ln(3)
    
    # === FOOTER ===
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(pdf.w - 20, 5, "© Stadt Osnabrück - KI-Compliance-Tool", align="C", ln=1)
    
    # Gib PDF als bytes zurück
    return bytes(pdf.output(dest='S'))


# ============================================================================
# DATEN-EXPORT-HILFEN
# ============================================================================

def assessment_to_dict(assessment: AssessmentState) -> dict:
    """
    Konvertiert ein AssessmentState-Objekt in ein Dictionary.
    
    Nützlich für JSON/CSV-Export.
    """
    return {
        "projektname": assessment.projektname,
        "fachbereich": assessment.fachbereich,
        "zweck": assessment.zweck,
        "funktionsweise": assessment.funktionsweise,
        "nutzungsart": assessment.nutzungsart,
        "ai_kritische_infra": assessment.ai_kritische_infra,
        "ai_personal": assessment.ai_personal,
        "ai_rechtswirkung": assessment.ai_rechtswirkung,
        "ai_biometrie": assessment.ai_biometrie,
        "ai_buerger_interaktion": assessment.ai_buerger_interaktion,
        "ai_role_betreiber": assessment.ai_role_betreiber,
        "ai_subliminal_harmful": assessment.ai_subliminal_harmful,
        "ai_exploits_vulnerability": assessment.ai_exploits_vulnerability,
        "ai_social_scoring": assessment.ai_social_scoring,
        "ai_biometric_identification": assessment.ai_biometric_identification,
        "ai_area_biometry": assessment.ai_area_biometry,
        "ai_area_critical": assessment.ai_area_critical,
        "ai_area_education": assessment.ai_area_education,
        "ai_area_employment": assessment.ai_area_employment,
        "ai_area_public_services": assessment.ai_area_public_services,
        "ai_area_law_enforcement": assessment.ai_area_law_enforcement,
        "ai_area_migration": assessment.ai_area_migration,
        "ai_area_justice": assessment.ai_area_justice,
        "ai_gpai": assessment.ai_gpai,
        "ai_gpai_flops": assessment.ai_gpai_flops,
        "dsgvo_personenbezogen": assessment.dsgvo_personenbezogen,
        "dsgvo_sensitive": assessment.dsgvo_sensitive,
        "dsgvo_profiling": assessment.dsgvo_profiling,
        "dsgvo_auto_entscheidung": assessment.dsgvo_auto_entscheidung,
        "dsgvo_drittland": assessment.dsgvo_drittland,
        "dsgvo_datenmenge": assessment.dsgvo_datenmenge,
        "dsgvo_toms": assessment.dsgvo_toms,
    }


# ============================================================================
# LOGGING-HILFEN (für Audits)
# ============================================================================

def log_assessment_started(assessment_name: str) -> None:
    """
    Logt, dass ein neues Assessment gestartet wurde.
    
    Hinweis: In der aktuellen Implementierung nur ein Placeholder.
    In Produktion könnte dies in einer Datenbank oder Log-Datei gespeichert werden.
    """
    # TODO: Echtes Logging implementieren
    pass


def log_assessment_completed(assessment_name: str, classification: str, risk_level: str) -> None:
    """
    Logt, dass ein Assessment abgeschlossen wurde.
    
    Hinweis: In der aktuellen Implementierung nur ein Placeholder.
    """
    # TODO: Echtes Logging implementieren
    pass
