"""
Wizard - Interaktive Assessment-Fragebogen.

Der Wizard führt Nutzer durch ein strukturiertes Interview mit Fragen zu:
1. Basisdaten des KI-Systems
2. EU AI Act Klassifizierungsmerkmale
3. DSGVO Datenschutz-Merkmale
4. Abschluss und Bewertung

Session State verwaltend:
- st.session_state.assessment: AssessmentState mit aktuellen Eingaben
- st.session_state.wizard_step: Aktuelle Schritt-Nummer (0-5)
"""

import streamlit as st
from logic.models import AssessmentState
from logic.ai_act import classify
from logic.dsgvo import assess


def show(navigate):
    """
    Rendert die Wizard-Seite (multi-step form).
    
    Args:
        navigate: Funktion zum Navigieren zwischen Seiten
    """
    
    # Initialisiere Session State falls nicht vorhanden
    if "assessment" not in st.session_state:
        st.session_state.assessment = AssessmentState()
    # Migration: ältere AssessmentState-Objekte können fehlende Attribute haben
    _ensure_assessment_fields()
    
    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 0
    
    # Header
    st.title("🧙 KI-Compliance-Wizard")
    st.markdown("---")
    
    # Fortschrittsanzeige
    _show_progress_bar()
    
    # Rendern des aktuellen Schritts
    current_step = st.session_state.wizard_step
    
    if current_step == 0:
        _step_basisdaten()
    elif current_step == 1:
        _step_ai_act_part1()
    elif current_step == 2:
        _step_ai_act_part2()
    elif current_step == 3:
        _step_dsgvo_part1()
    elif current_step == 4:
        _step_dsgvo_part2()
    elif current_step == 5:
        _step_review_and_submit(navigate)
    
    # Navigation-Buttons
    st.markdown("---")
    _show_navigation_buttons(navigate)



# ============================================================================
# HELPERS
# ============================================================================

def _ensure_assessment_fields() -> None:
    """
    Stellt sicher, dass alle erwarteten Attribute im AssessmentState vorhanden sind.

    Diese Funktion wird beim Laden des Wizards verwendet, um ältere Session-State-
    Objekte zu migrieren, die vor der Einführung neuer Fragen angelegt wurden.
    Fehlende boolsche Felder werden mit False initialisiert, numerische mit 0.
    """
    default_values = {
        "ai_role_betreiber": False,
        "ai_subliminal_harmful": False,
        "ai_exploits_vulnerability": False,
        "ai_social_scoring": False,
        "ai_biometric_identification": False,
        "ai_area_biometry": False,
        "ai_area_critical": False,
        "ai_area_education": False,
        "ai_area_employment": False,
        "ai_area_public_services": False,
        "ai_area_law_enforcement": False,
        "ai_area_migration": False,
        "ai_area_justice": False,
        "ai_gpai": False,
        "ai_gpai_flops": 0.0,
    }
    assessment = st.session_state.assessment
    for field, default in default_values.items():
        if not hasattr(assessment, field):
            setattr(assessment, field, default)

# ============================================================================
# FORTSCHRITTSANZEIGE
# ============================================================================

def _show_progress_bar() -> None:
    """Zeigt eine Fortschrittsleiste an."""
    steps_total = 6
    current_step = st.session_state.wizard_step + 1
    progress = current_step / steps_total
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.progress(progress)
    with col2:
        st.caption(f"Schritt {current_step} von {steps_total}")


# ============================================================================
# SCHRITT 0: BASISDATEN
# ============================================================================

def _step_basisdaten() -> None:
    """Erfasst Basisdaten über das KI-System."""
    st.subheader("📝 Schritt 1: Basisdaten")
    st.write("Beschreiben Sie das KI-System grundlegend.")
    
    assessment = st.session_state.assessment
    
    st.session_state.assessment.projektname = st.text_input(
        "Name des KI-Systems",
        value=assessment.projektname,
        help="Z. B. 'Kreditvergabe-Chatbot', 'Emailfilter', 'Diagnose-Support'"
    )
    
    st.session_state.assessment.fachbereich = st.text_input(
        "Zuständiger Fachbereich",
        value=assessment.fachbereich,
        help="Z. B. 'FB 68', 'OSB',  'Referat 15'"
    )
    
    st.session_state.assessment.zweck = st.text_area(
        "Worum geht es? (Geschäftszweck)",
        value=assessment.zweck,
        height=100,
        help="Kurze Beschreibung des Zwecks"
    )
    
    st.session_state.assessment.funktionsweise = st.text_area(
        "Wie funktioniert die KI technisch?",
        value=assessment.funktionsweise,
        height=100,
        help="Z. B. 'Großes Sprachmodell', 'AddOn Fachverfahren'"
    )
    
    st.session_state.assessment.nutzungsart = st.text_area(
        "Wie wird die KI eingesetzt?",
        value=assessment.nutzungsart,
        height=100,
        help="Z. B. 'Zur Supportanfrage-Routing', 'Zur Entscheidungsvorbereitung', 'Zur Analyse'"
    )


# ============================================================================
# SCHRITT 1: EU AI ACT - TEIL 1
# ============================================================================

def _step_ai_act_part1() -> None:
    """EU AI Act Klassifizierung - Teil 1: Infrastruktur & Rechtswirkung."""
    st.subheader("⚖️ Schritt 2: EU AI Act - Teil 1: Verbotene Systeme")
    st.write("Klassifizierungsfragen nach EU Regulation on Artificial Intelligence.")
    
    assessment = st.session_state.assessment
    
    # Rolle des Systems
    st.session_state.assessment.ai_role_betreiber = st.checkbox(
        "Wird das System von der Stadt in der Rolle des Betreibers betrieben?",
        value=assessment.ai_role_betreiber,
        help="Nach Osnabrücker Vorgabe ist nur die Betreiberrolle zulässig."
    )
    
    st.markdown("---")
    st.write("**Prüfung auf unzulässige Praxen (Art. 5 EU AI Act)**")
    st.session_state.assessment.ai_subliminal_harmful = st.checkbox(
        "Beeinflusst das System Personen direkt oder unterschwellig in schadhafter Weise?",
        value=assessment.ai_subliminal_harmful
    )
    st.session_state.assessment.ai_exploits_vulnerability = st.checkbox(
        "Adressiert das System Alter, geistige oder körperliche Behinderung in schadhafter Weise?",
        value=assessment.ai_exploits_vulnerability
    )
    st.session_state.assessment.ai_social_scoring = st.checkbox(
        "Bewertet das System die Vertrauenswürdigkeit basierend auf Verhalten oder Vorhersagen?",
        value=assessment.ai_social_scoring
    )
    st.session_state.assessment.ai_biometric_identification = st.checkbox(
        "Verwendet es biometrische Daten zur Identifizierung?",
        value=assessment.ai_biometric_identification
    )
    
    st.markdown("---")
    
    st.session_state.assessment.ai_kritische_infra = st.checkbox(
        "Handelt es sich um eine kritische Infrastruktur oder beeinflusst das System solche?",
        value=assessment.ai_kritische_infra,
        help="Z. B. Stromnetze, Verkehrssysteme, Gesundheitssysteme"
    )
    
    st.session_state.assessment.ai_personal = st.checkbox(
        "Hat das KI-System Zugriff auf personenbezogene Daten?",
        value=assessment.ai_personal,
        help="Z. B. Namen, Email-Adressen, IP-Adressen"
    )
    
    st.session_state.assessment.ai_rechtswirkung = st.checkbox(
        "Erzeugt das System Entscheidungen mit Rechtswirkung?",
        value=assessment.ai_rechtswirkung,
        help="Entscheidungen, die echte Rechtsfolgen haben (z. B. Ablehnung eines Antrags)"
    )


# ============================================================================
# SCHRITT 2: EU AI ACT - TEIL 2
# ============================================================================

def _step_ai_act_part2() -> None:
    """EU AI Act Klassifizierung - Teil 2: Biometrie & Bürger."""
    st.subheader("⚖️ Schritt 3: EU AI Act - Teil 2")
    st.write("Weitere Klassifizierungsfragen zu spezifischen Technologien und Kontexten.")
    
    assessment = st.session_state.assessment
    
    st.markdown("**Einsatzbereiche (Hochrisiko-Indikatoren)**")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.assessment.ai_area_biometry = st.checkbox(
            "Biometrie (z. B. Gesichtserkennung, Stimmerkennung)",
            value=assessment.ai_area_biometry
        )
        st.session_state.assessment.ai_area_critical = st.checkbox(
            "Kritische Infrastruktur (Wasser, Strom, Gas, Verwaltung)",
            value=assessment.ai_area_critical
        )
        st.session_state.assessment.ai_area_education = st.checkbox(
            "Bildung / Ausbildung", value=assessment.ai_area_education
        )
        st.session_state.assessment.ai_area_employment = st.checkbox(
            "Beschäftigung / Personalmanagement", value=assessment.ai_area_employment
        )
    with col2:
        st.session_state.assessment.ai_area_public_services = st.checkbox(
            "Öffentliche Dienste (Notrufe, Kreditwürdigkeit)",
            value=assessment.ai_area_public_services
        )
        st.session_state.assessment.ai_area_law_enforcement = st.checkbox(
            "Strafverfolgung / Justiz", value=assessment.ai_area_law_enforcement
        )
        st.session_state.assessment.ai_area_migration = st.checkbox(
            "Migration / Asyl / Grenzmanagement", value=assessment.ai_area_migration
        )
        st.session_state.assessment.ai_area_justice = st.checkbox(
            "Rechtspflege", value=assessment.ai_area_justice
        )
    
    st.markdown("---")
    
    st.session_state.assessment.ai_biometrie = st.checkbox(
        "Nutzt das System biometrische Daten oder Erkennung?",
        value=assessment.ai_biometrie,
        help="Z. B. Gesichtserkennung, Fingerabdruckerkennung, Stimmerkennung"
    )
    
    st.session_state.assessment.ai_buerger_interaktion = st.checkbox(
        "Interagiert das System direkt mit Bürger*innen?",
        value=assessment.ai_buerger_interaktion,
        help="Z. B. Chatbot an der Website, automatisierte Anrufe, öffentliche Anwendungen"
    )
    
    st.info(
        "💡 **Hinweis**: Die Kombination dieser Antworten führt zu einer Klassifizierung "
        "nach EU AI Act (Verboten / Hochrisiko / Transparenzpflicht / Minimal)."
    )


# ============================================================================
# SCHRITT 3: DSGVO - TEIL 1
# ============================================================================

def _step_dsgvo_part1() -> None:
    """DSGVO-Fragent - Teil 1: Datenarten."""
    st.subheader("🔒 Schritt 4: DSGVO - Teil 1")
    st.write("Datenschutz-Risikoanalyse nach EU-Datenschutzgrundverordnung.")
    
    assessment = st.session_state.assessment
    
    st.session_state.assessment.dsgvo_personenbezogen = st.checkbox(
        "Verarbeitet das System personenbezogene Daten?",
        value=assessment.dsgvo_personenbezogen,
        help="Namen, Adressen, Mail, Telefon, IP-Adressen, Konten-IDs, etc."
    )
    
    st.session_state.assessment.dsgvo_sensitive = st.checkbox(
        "Verarbeitet das System besondere Kategorien (Art. 9 DSGVO)?",
        value=assessment.dsgvo_sensitive,
        help="Ethnie, Gesundheit, Gewerkschaft, biometrische Daten, genetische Daten, strafrechtliche Daten"
    )
    
    st.session_state.assessment.dsgvo_datenmenge = st.radio(
        "Wie groß ist die Datenmenge?",
        options=["gering", "mittel", "gross"],
        index=["gering", "mittel", "gross"].index(assessment.dsgvo_datenmenge),
        help="Gering: <1000 Personen | Mittel: 1000-100k | Groß: >100k"
    )


# ============================================================================
# SCHRITT 4: DSGVO - TEIL 2
# ============================================================================

def _step_dsgvo_part2() -> None:
    """DSGVO-Fragen - Teil 2: Verarbeitung & Besonderheiten."""
    st.subheader("🔒 Schritt 5: DSGVO - Teil 2")
    st.write("Weitere Datenschutz-Risikoaspekte.")
    
    assessment = st.session_state.assessment
    
    st.session_state.assessment.dsgvo_profiling = st.checkbox(
        "Erstellt das System Profile oder Segmentierungen?",
        value=assessment.dsgvo_profiling,
        help="Z. B. Risikogruppen, Zielgruppen, Kundentypen"
    )
    
    st.session_state.assessment.dsgvo_auto_entscheidung = st.checkbox(
        "Trifft das System automatisierte Einzelfall-Entscheidungen?",
        value=assessment.dsgvo_auto_entscheidung,
        help="Entscheidungen ohne menschliche Überprüfung (Art. 22 DSGVO)"
    )
    
    st.session_state.assessment.dsgvo_drittland = st.checkbox(
        "Werden Daten außerhalb der EU verarbeitet?",
        value=assessment.dsgvo_drittland,
        help="USA, Asien, oder andere Nicht-EWR-Länder"
    )
    
    st.session_state.assessment.dsgvo_toms = st.radio(
        "Sind Technische und Organisatorische Maßnahmen (TOMs) implementiert?",
        options=["ja", "nein"],
        index=0 if assessment.dsgvo_toms == "ja" else 1,
        help="Verschlüsselung, Zugriffskontrolle, Audit-Logs, etc."
    )


# ============================================================================
# SCHRITT 5: REVIEW & SUBMIT
# ============================================================================

def _step_review_and_submit(navigate) -> None:
    """Review der Eingaben und Absenden für Bewertung."""
    st.subheader("✅ Schritt 6: Überprüfung & Bewertung")
    
    assessment = st.session_state.assessment
    
    # Validierung
    if not assessment.projektname or not assessment.zweck:
        st.error("❌ Bitte füllen Sie mindestens Name und Zweck aus.")
        return
    
    # Zusammenfassung anzeigen
    st.markdown("#### 📋 Zusammenfassung der Eingaben")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Name:** {assessment.projektname}")
        st.write(f"**Fachbereich:** {assessment.fachbereich}")
        st.write(f"**Zweck:** {assessment.zweck[:100]}...")
    with col2:
        # berechne maximale Anzahl der abgefragten Flags (struktur dupliziert aus _count_ai_act_flags)
        total_ai_flags = len([
            assessment.ai_role_betreiber,
            assessment.ai_subliminal_harmful,
            assessment.ai_exploits_vulnerability,
            assessment.ai_social_scoring,
            assessment.ai_biometric_identification,
            assessment.ai_kritische_infra,
            assessment.ai_personal,
            assessment.ai_rechtswirkung,
            assessment.ai_biometrie,
            assessment.ai_buerger_interaktion,
            assessment.ai_area_biometry,
            assessment.ai_area_critical,
            assessment.ai_area_education,
            assessment.ai_area_employment,
            assessment.ai_area_public_services,
            assessment.ai_area_law_enforcement,
            assessment.ai_area_migration,
            assessment.ai_area_justice,
        ])
        st.write(f"**EU AI Act - Indikatoren ausgefüllt:** {_count_ai_act_flags(assessment)}/{total_ai_flags}")
        st.write(f"**DSGVO - Risiko-Indikatoren:** {_count_dsgvo_flags(assessment)}/5")
    
    st.markdown("---")
    
    # Submit-Button
    if st.button("🚀 Bewertung durchführen!", use_container_width=True, type="primary"):
        _perform_assessment(navigate)


def _count_ai_act_flags(assessment: AssessmentState) -> int:
    """Zählt positive Flags für EU AI Act inkl. Osnabrück-Erweiterungen."""
    return sum([
        assessment.ai_role_betreiber,
        assessment.ai_subliminal_harmful,
        assessment.ai_exploits_vulnerability,
        assessment.ai_social_scoring,
        assessment.ai_biometric_identification,
        assessment.ai_kritische_infra,
        assessment.ai_personal,
        assessment.ai_rechtswirkung,
        assessment.ai_biometrie,
        assessment.ai_buerger_interaktion,
        # KPIs für Einsatzbereiche zählen ebenfalls als Indikatoren
        assessment.ai_area_biometry,
        assessment.ai_area_critical,
        assessment.ai_area_education,
        assessment.ai_area_employment,
        assessment.ai_area_public_services,
        assessment.ai_area_law_enforcement,
        assessment.ai_area_migration,
        assessment.ai_area_justice,
    ])


def _count_dsgvo_flags(assessment: AssessmentState) -> int:
    """Zählt positive DSGVO-Flags."""
    return sum([
        assessment.dsgvo_personenbezogen,
        assessment.dsgvo_sensitive,
        assessment.dsgvo_profiling,
        assessment.dsgvo_auto_entscheidung,
        assessment.dsgvo_drittland,
    ])


def _perform_assessment(navigate) -> None:
    """
    Führt die Bewertung durch:
    1. Ruft classify() auf
    2. Ruft assess() auf
    3. Speichert Ergebnisse in st.session_state
    4. Navigiert zur result-Seite
    """
    assessment = st.session_state.assessment
    
    # AI Act Klassifizierung
    st.session_state.ai_act_result = classify(assessment)
    
    # DSGVO Risikoanalyse
    st.session_state.dsgvo_result = assess(assessment)
    
    # Markiere als abgeschlossen
    st.session_state.assessment_completed = True
    
    # Navigiere zur Ergebnis-Seite
    st.success("✅ Bewertung abgeschlossen! Leite weiter...")
    st.balloons()
    navigate("result")


# ============================================================================
# NAVIGATION-BUTTONS
# ============================================================================

def _show_navigation_buttons(navigate) -> None:
    """Zeigt Zurück/Weiter-Navigation."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⬅️ Zurück", use_container_width=True, key="btn_wizard_back"):
            if st.session_state.wizard_step > 0:
                st.session_state.wizard_step -= 1
                st.rerun()
    
    with col2:
        if st.button("❌ Abbrechen", use_container_width=True, key="btn_wizard_cancel"):
            st.session_state.wizard_step = 0
            navigate("dashboard")
    
    with col3:
        is_last_step = st.session_state.wizard_step == 5
        button_label = "✅ Bewertung" if is_last_step else "Weiter ➡️"
        
        if st.button(button_label, use_container_width=True, key="btn_wizard_next"):
            if st.session_state.wizard_step < 5:
                st.session_state.wizard_step += 1
                st.rerun()