"""
Dashboard - Einstiegsseite der KI-Compliance-App.
"""

import streamlit as st
from logic.models import AssessmentState, ComplianceAssessment
from utils import helpers, legal_sources
import pandas as pd


def show(navigate):
    """
    Rendert die Dashboard-Seite mit Tabellenansicht und korrigierter Button-Logik.
    """
    # === HEADER ===
    st.set_page_config(
        page_title="KI-System Klassifizierung",
        page_icon="⚖️",
        layout="wide"
    )
    
    st.title("⚖️ KI-System Klassifizierung")
    st.markdown("---")
    
    # ============================================================================
    # SIDEBAR - NAVIGATION & HAUPTBUTTONS
    # ============================================================================
    with st.sidebar:
        st.header("🎮 Navigation")
        st.markdown("Verwalten Sie hier Ihre Assessments.")
        
        # Button 1: Neues Assessment
        if st.button(
            "🚀 Neues Assessment starten",
            key="btn_new_assessment",
            use_container_width=True,
            type="primary"
        ):
            _initialize_new_assessment()
            navigate("wizard")
        
        # FIX: Button ist jetzt ausgegraut, wenn das Assessment bereits ABGESCHLOSSEN wurde
        button_disabled = not _has_existing_assessment() or st.session_state.get("assessment_completed", False)
        if st.button(
            "📋 Letztes Assessment fortsetzen",
            key="btn_continue_assessment",
            use_container_width=True,
            disabled=button_disabled
        ):
            navigate("wizard")
        
        # Button 3: Ergebnisse anzeigen
        if st.button(
            "✅ Ergebnisse anzeigen",
            key="btn_show_results",
            use_container_width=True,
            disabled=not _has_completed_assessment()
        ):
            navigate("result")
            
        st.markdown("---")
        st.caption("Stadt Osnabrück — IT-Governance")

    # ============================================================================
    # HAUPTBEREICH
    # ============================================================================
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"""
        ### Klassifizierung von KI-Systemen nach [EU AI Act]({legal_sources.EXPLORER_URL})
        
        - **EU AI Act**: Klassifizierung nach Risikoniveau und erforderlichen Maßnahmen
        
        #### Wie funktioniert's?
        1. **Wizard starten**: Aktiv Fragen zum KI-System in der Sidebar über den Button starten.
        2. **Automatische Bewertung**: AI Act-Klassifizierung erfolgt im Hintergrund.
        3. **Ergebnisse anzeigen**: Detaillierte Einschätzungen und Anforderungen einsehen.
        4. **PDF-Export**: Dokumentation für Ihre Governance herunterladen.
        """)
    with col2:
        st.info("""
            **Version:** 1.0  
            **Status:** Alpha  
            ⚠️ *Keine rechtliche Auskunft - nur Risikobewertung*
        """)
    
    st.markdown("---")
    
    # Tabelle und Aktionen anzeigen
    _show_saved_assessments(navigate)
    
    st.markdown("---")
    st.caption("© Stadt Osnabrück - Governance & KI-Compliance")


# ============================================================================
# PRIVATE HILFSFUNKTIONEN
# ============================================================================

def _initialize_new_assessment() -> None:
    """Initialisiert ein neues Assessment im Session State."""
    st.session_state.assessment = AssessmentState()
    st.session_state.wizard_step = 0
    st.session_state.assessment_completed = False
    st.session_state.ai_act_result = None


def _has_existing_assessment() -> bool:
    return (
        "assessment" in st.session_state and
        st.session_state.assessment is not None and
        st.session_state.wizard_step is not None
    )


def _has_completed_assessment() -> bool:
    return (
        _has_existing_assessment() and
        st.session_state.get("assessment_completed", False) and
        st.session_state.get("ai_act_result") is not None
    )


def _show_saved_assessments(navigate) -> None:
    """Zeigt das KI-Register in Tabellenform mit separater Nachbearbeitungsfunktion."""
    st.subheader("📚 Bisherige Assessments (Datenbank)")
    
    assessments = helpers.load_all_assessments()
    if not assessments:
        st.info("Noch keine Assessments in der Datenbank gespeichert. Starten Sie ein neues Assessment in der Sidebar!")
        return
    
    table_data = []
    for ass in assessments:
        raw_class = ass['classification']
        risikoklasse = "Geringes Risiko"
        massnahmen = "Keine spezifischen Pflichten"
        
        if raw_class == "Verboten":
            risikoklasse = "Verboten"
            massnahmen = "Nicht zulässig"
        elif raw_class == "Hochrisiko":
            risikoklasse = "Hochrisiko"
            massnahmen = "Umfangreiche Compliance-Pflichten / In OS unzulässig"
        elif raw_class in ["Transparenzpflicht", "Begrenztes Risiko"]:
            risikoklasse = "Begrenztes Risiko"
            massnahmen = "Transparenzpflicht"
            
        table_data.append({
            "ID": ass['filepath'],
            "Name": ass['projektname'],
            "Fachbereich": ass['fachbereich'],
            "Risikoklasse": risikoklasse,
            "Maßnahmen": massnahmen,
            "Datum": ass['timestamp']
        })
    
    df = pd.DataFrame(table_data)
    st.dataframe(df[["Name", "Risikoklasse", "Maßnahmen", "Datum", "Fachbereich"]], use_container_width=True, hide_index=True)
    
    st.markdown("---")
    st.write("⚙️ **Aktionen für bestehende Datensätze:**")
    
    options_map = {f"{ass['projektname']} ({ass['timestamp']})": ass['filepath'] for ass in assessments}
    selected_label = st.selectbox("Wählen Sie ein Assessment aus der Tabelle aus:", list(options_map.keys()))
    
    if selected_label:
        selected_id = options_map[selected_label]
        
        # 4 Spalten für die 4 Aktionen (Anzeigen, Nachbearbeiten, PDF, Löschen)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("👁️ Ergebnisse anzeigen", key="btn_view_tbl", use_container_width=True):
                _load_assessment_and_show(selected_id, navigate, edit_mode=False)
                
        with col2:
            # FIX: Neuer Zusatzbutton zur gezielten Nachbearbeitung geschlossener Datensätze
            if st.button("✏️ Nachbearbeiten", key="btn_edit_tbl", use_container_width=True):
                _load_assessment_and_show(selected_id, navigate, edit_mode=True)
                
        with col3:
            if st.button("📥 PDF-Bericht laden", key="btn_pdf_tbl", use_container_width=True):
                _load_and_download_pdf(selected_id)
                
        with col4:
            if st.button("🗑️ Permanent löschen", key="btn_delete_tbl", use_container_width=True, type="primary"):
                if helpers.delete_assessment(selected_id):
                    st.success("Erfolgreich gelöscht!")
                    st.rerun()
                else:
                    st.error("Fehler beim Löschen aus der Datenbank")


def _load_assessment_and_show(filepath: str, navigate, edit_mode: bool = False) -> None:
    """Lädt ein Assessment aus der DB. Springt bei edit_mode=True in den Wizard, sonst zum Ergebnis."""
    try:
        data = helpers.load_assessment(filepath)
        assessment_dict = data.get("assessment", {})
        nutzer_interaktion = assessment_dict.get("ai_nutzer_interaktion", assessment_dict.get("ai_buerger_interaktion", False))
        
        assessment = AssessmentState(
            projektname=assessment_dict.get("projektname", ""),
            fachbereich=assessment_dict.get("fachbereich", ""),
            zweck=assessment_dict.get("zweck", ""),
            funktionsweise=assessment_dict.get("funktionsweise", ""),
            nutzungsart=assessment_dict.get("nutzungsart", ""),
            ai_role_betreiber=assessment_dict.get("ai_role_betreiber", False),
            ai_subliminal_harmful=assessment_dict.get("ai_subliminal_harmful", False),
            ai_exploits_vulnerability=assessment_dict.get("ai_exploits_vulnerability", False),
            ai_social_scoring=assessment_dict.get("ai_social_scoring", False),
            ai_biometric_identification=assessment_dict.get("ai_biometric_identification", False),
            ai_sicherheitskomponente=assessment_dict.get("ai_sicherheitskomponente", False),
            ai_konformitaetsbewertung=assessment_dict.get("ai_konformitaetsbewertung", False),
            ai_eu_datenbank_gelistet=assessment_dict.get("ai_eu_datenbank_gelistet", False),
            ai_area_biometry=assessment_dict.get("ai_area_biometry", False),
            ai_area_critical=assessment_dict.get("ai_area_critical", False),
            ai_area_education=assessment_dict.get("ai_area_education", False),
            ai_area_employment=assessment_dict.get("ai_area_employment", False),
            ai_area_public_services=assessment_dict.get("ai_area_public_services", False),
            ai_area_law_enforcement=assessment_dict.get("ai_area_law_enforcement", False),
            ai_area_migration=assessment_dict.get("ai_area_migration", False),
            ai_area_justice=assessment_dict.get("ai_area_justice", False),
            ai_gpai=assessment_dict.get("ai_gpai", False),
            ai_gpai_flops=assessment_dict.get("ai_gpai_flops", 0.0),
            ai_kritische_infra=assessment_dict.get("ai_kritische_infra", False),
            ai_personal=assessment_dict.get("ai_personal", False),
            ai_rechtswirkung=assessment_dict.get("ai_rechtswirkung", False),
            ai_biometrie=assessment_dict.get("ai_biometrie", False),
            ai_nutzer_interaktion=nutzer_interaktion,
            ai_emotionserkennung_kategorisierung=assessment_dict.get("ai_emotionserkennung_kategorisierung", False),
            ai_deepfake=assessment_dict.get("ai_deepfake", False),
            ai_texte_oeffentliches_interesse=assessment_dict.get("ai_texte_oeffentliches_interesse", False),
            ai_menschliche_redaktionshoheit=assessment_dict.get("ai_menschliche_redaktionshoheit", False),
        )
        
        st.session_state.assessment = assessment
        
        from logic.models import AIActResult
        ai_act_data = data.get("ai_act_result", {})
        st.session_state.ai_act_result = AIActResult(
            classification=ai_act_data.get("classification", ""),
            reasoning=ai_act_data.get("reasoning", ""),
            requirements=ai_act_data.get("requirements", []),
        )
        
        # Logische Verzweigung je nach gedrücktem Button
        if edit_mode:
            st.session_state.assessment_completed = False # Entsperren für Fortsetzen-Button im Zustand "In Bearbeitung"
            st.session_state.wizard_step = 0              # Start bei Schritt 1
            st.success("Datensatz geladen. Sie befinden sich nun im Bearbeitungsmodus.")
            navigate("wizard")
        else:
            st.session_state.assessment_completed = True  # Bleibt gesperrt
            st.session_state.wizard_step = 0
            navigate("result")
            
    except Exception as e:
        st.error(f"Fehler beim Laden des Assessments: {e}")


def _load_and_download_pdf(filepath: str) -> None:
    """Lädt ein Assessment aus der DB und stößt den Binärdownload an."""
    try:
        data = helpers.load_assessment(filepath)
        from logic.models import AssessmentState, AIActResult, DSGVOResult
        
        assessment_dict = data.get("assessment", {})
        nutzer_interaktion = assessment_dict.get("ai_nutzer_interaktion", assessment_dict.get("ai_buerger_interaktion", False))
        
        assessment = AssessmentState(
            projektname=assessment_dict.get("projektname", ""),
            fachbereich=assessment_dict.get("fachbereich", ""),
            zweck=assessment_dict.get("zweck", ""),
            funktionsweise=assessment_dict.get("funktionsweise", ""),
            nutzungsart=assessment_dict.get("nutzungsart", ""),
            ai_role_betreiber=assessment_dict.get("ai_role_betreiber", False),
            ai_subliminal_harmful=assessment_dict.get("ai_subliminal_harmful", False),
            ai_exploits_vulnerability=assessment_dict.get("ai_exploits_vulnerability", False),
            ai_social_scoring=assessment_dict.get("ai_social_scoring", False),
            ai_biometric_identification=assessment_dict.get("ai_biometric_identification", False),
            ai_sicherheitskomponente=assessment_dict.get("ai_sicherheitskomponente", False),
            ai_konformitaetsbewertung=assessment_dict.get("ai_konformitaetsbewertung", False),
            ai_eu_datenbank_gelistet=assessment_dict.get("ai_eu_datenbank_gelistet", False),
            ai_area_biometry=assessment_dict.get("ai_area_biometry", False),
            ai_area_critical=assessment_dict.get("ai_area_critical", False),
            ai_area_education=assessment_dict.get("ai_area_education", False),
            ai_area_employment=assessment_dict.get("ai_area_employment", False),
            ai_area_public_services=assessment_dict.get("ai_area_public_services", False),
            ai_area_law_enforcement=assessment_dict.get("ai_area_law_enforcement", False),
            ai_area_migration=assessment_dict.get("ai_area_migration", False),
            ai_area_justice=assessment_dict.get("ai_area_justice", False),
            ai_gpai=assessment_dict.get("ai_gpai", False),
            ai_gpai_flops=assessment_dict.get("ai_gpai_flops", 0.0),
            ai_kritische_infra=assessment_dict.get("ai_kritische_infra", False),
            ai_personal=assessment_dict.get("ai_personal", False),
            ai_rechtswirkung=assessment_dict.get("ai_rechtswirkung", False),
            ai_biometrie=assessment_dict.get("ai_biometrie", False),
            ai_nutzer_interaktion=nutzer_interaktion,
            ai_emotionserkennung_kategorisierung=assessment_dict.get("ai_emotionserkennung_kategorisierung", False),
            ai_deepfake=assessment_dict.get("ai_deepfake", False),
            ai_texte_oeffentliches_interesse=assessment_dict.get("ai_texte_oeffentliches_interesse", False),
            ai_menschliche_redaktionshoheit=assessment_dict.get("ai_menschliche_redaktionshoheit", False),
        )
        
        ai_act_data = data.get("ai_act_result", {})
        ai_act_result = AIActResult(
            classification=ai_act_data.get("classification", ""),
            reasoning=ai_act_data.get("reasoning", ""),
            requirements=ai_act_data.get("requirements", []),
            transparency_requirements=ai_act_data.get("transparency_requirements", []),
        )
        
        pdf_data = helpers.generate_pdf_report(assessment, ai_act_result, DSGVOResult())
        filename = f"KI-Assessment_{assessment.projektname.replace(' ', '_')}.pdf"
        st.download_button(
            label="📥 PDF runterladen",
            data=pdf_data,
            file_name=filename,
            mime="application/pdf",
            key="btn_pdf_download_historical"
        )
    except Exception as e:
        st.error(f"Fehler beim PDF-Export: {e}")