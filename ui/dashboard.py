"""
Dashboard - Einstiegsseite der KI-Compliance-App.

Diese Seite ist die Lobby der Anwendung und bietet:
- Willkommensnachricht
- Button zum Starten einer neuen Bewertung
- Überblick über die App-Funktionalität
- Liste bisheriger Assessments
"""

import streamlit as st
from logic.models import AssessmentState, ComplianceAssessment
from utils import helpers


def show(navigate):
    """
    Rendert die Dashboard-Seite.
    
    Args:
        navigate: Funktion zum Navigieren zu anderen Seiten
                 (navigate("wizard"), navigate("result"), etc.)
    """
    
    # === HEADER ===
    st.set_page_config(
        page_title="KI-System Klassifizierung",
        page_icon="⚖️",
        layout="wide"
    )
    
    st.title("⚖️ KI-System Klassifizierung")
    st.markdown("---")
    
    # === WILLKOMMENSNACHRICHT ===
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### Klassifizierung von KI-Systeme nach EU AI Act & DSGVO
        
        - **EU AI Act**: Klassifizierung nach Risikoniveau und erforderlichen Maßnahmen
        - **DSGVO**: Datenschutz-Risikoanalyse und Anforderungen
        
        #### Wie funktioniert's?
        
        1. **Wizard starten**: Aktiv Fragen zum KI-System beantworten
        2. **Automatische Bewertung**: AI Act- und DSGVO-Klassifizierung
        3. **Ergebnisse anzeigen**: Detaillierte Einschätzungen und Anforderungen
        4. **PDF-Export** (optional): Dokumentation für Ihre Governance
        """)
    
    with col2:
        # etwas Abstand nach oben bringen
        st.markdown("\n\n")
        st.info(
            """
            **Version:** 1.0  
            **Status:** Alpha  
            
            ⚠️ *Keine rechtliche Auskunft - nur Risikobewertung*
            """
        )
    
    st.markdown("---")
    
    # === HAUPTBUTTONS ===
    col_action1, col_action2, col_action3 = st.columns(3)
    
    with col_action1:
        if st.button(
            "🚀 Neues Assessment starten",
            key="btn_new_assessment",
            use_container_width=True,
            type="primary"
        ):
            _initialize_new_assessment()
            navigate("wizard")
    
    with col_action2:
        if st.button(
            "📋 Letztes Assessment fortsetzen",
            key="btn_continue_assessment",
            use_container_width=True,
            disabled=not _has_existing_assessment()
        ):
            navigate("wizard")
    
    with col_action3:
        if st.button(
            "✅ Ergebnisse anzeigen",
            key="btn_show_results",
            use_container_width=True,
            disabled=not _has_completed_assessment()
        ):
            navigate("result")
    
    st.markdown("---")
    
    # === FEATURE-ÜBERSICHT ===
    st.subheader("📊 App-Features")
    
    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        st.markdown("""
        #### EU AI Act
        - Regelbasierte Klassifizierung
        - 4 Risikoklassen
        - Konkrete Anforderungen
        """)
    
    with col_f2:
        st.markdown("""
        #### DSGVO
        - Datenschutz-Risikoanalyse
        - DSFA-Erfordernis-Check
        - Bestimmung des Risikoniveaus
        """)
    
    with col_f3:
        st.markdown("""
        #### Governance
        - Session-basierte Assessments
        - Wiederverwendbare Vorlagen
        - Audit-Trail (Timestamp)
        """)
    
    st.markdown("---")
    
    # === BISHERIGE ASSESSMENTS ===
    _show_saved_assessments(navigate)
    
    st.markdown("---")
    st.subheader("❓ Häufige Fragen")
    
    with st.expander("Was ist ein KI-System?"):
        st.write("""
        Ein KI-System ist jede Softwarelösung, die Algorithmen des maschinellen Lernens, 
        der Statistik oder neuronale Netze nutzt, um Entscheidungen zu treffen, 
        Vorhersagen zu machen oder Inhalte zu generieren.
        
        Beispiele:
        - Chatbots, Sprachassistenten
        - Automatisierte Kreditvergabe
        - Gesichtserkennung
        - Sentiment-Analyse
        """)
    
    with st.expander("Wann ist eine DSFA erforderlich?"):
        st.write("""
        Eine Datenschutz-Folgenabschätzung (DSFA) ist nach Art. 35 DSGVO erforderlich bei:
        
        - Automatisierten Entscheidungsfindung mit Rechtswirkung
        - Großflächiger systematischer Überwachung
        - Verarbeitung großer Mengen sensibler Daten
        
        Wenn Sie sich unsicher sind, führt dieses Tool Sie durch die Analyse.
        """)
    
    with st.expander("Ist dieses Tool eine Rechtsberatung?"):
        st.write("""
        **Nein.** Dieses Tool ist ein **technisches Bewertungsinstrument**, keine Rechtsberatung.
        
        Es bietet strukturierte Risikoindikationen basierend auf Eingaben.
        Für verbindliche Rechtsauskünfte konsultieren Sie Ihre Rechtsabteilung.
        """)
    
    st.markdown("---")
    st.caption("© Stadt Osnabrück - Governance & KI-Compliance")


# ============================================================================
# PRIVATE HILFSFUNKTIONEN (für Session-State-Management)
# ============================================================================

def _initialize_new_assessment() -> None:
    """
    Initialisiert ein neues Assessment im Session State.
    
    Setzt st.session_state.assessment auf ein leeres AssessmentState,
    und st.session_state.wizard_step auf 0 (erste Frage).
    """
    st.session_state.assessment = AssessmentState()
    st.session_state.wizard_step = 0
    st.session_state.assessment_completed = False
    st.session_state.ai_act_result = None
    st.session_state.dsgvo_result = None


def _has_existing_assessment() -> bool:
    """Prüft, ob ein Assessment im Session State existiert."""
    return (
        "assessment" in st.session_state and
        st.session_state.assessment is not None and
        st.session_state.wizard_step is not None
    )


def _has_completed_assessment() -> bool:
    """Prüft, ob ein Assessment abgeschlossen wurde."""
    return (
        _has_existing_assessment() and
        st.session_state.get("assessment_completed", False) and
        st.session_state.get("ai_act_result") is not None and
        st.session_state.get("dsgvo_result") is not None
    )


def _show_saved_assessments(navigate) -> None:
    """Zeigt eine Liste der gespeicherten Assessments an."""
    st.subheader("📚 Bisherige Assessments")
    
    # Lade alle Assessments
    assessments = helpers.load_all_assessments()
    
    if not assessments:
        st.info("Noch keine Assessments gespeichert. Starten Sie ein neues Assessment, um zu beginnen!")
        return
    
    st.write(f"**{len(assessments)} gespeicherte(s) Assessment(s):**")
    
    # Zeige als Tabelle
    for idx, assessment in enumerate(assessments, 1):
        with st.expander(
            f"{idx}. {assessment['projektname']} — "
            f"{assessment['classification']} | "
            f"{assessment['risk_level']} "
            f"({assessment['timestamp']})"
        ):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button(
                    "👁️ Anzeigen",
                    key=f"btn_view_{idx}",
                    use_container_width=True
                ):
                    _load_assessment_and_show(assessment['filepath'], navigate)
            
            with col2:
                if st.button(
                    "📥 PDF",
                    key=f"btn_pdf_{idx}",
                    use_container_width=True
                ):
                    _load_and_download_pdf(assessment['filepath'])
            
            with col3:
                if st.button(
                    "🗑️ Löschen",
                    key=f"btn_delete_{idx}",
                    use_container_width=True
                ):
                    if helpers.delete_assessment(assessment['filepath']):
                        st.success("Assessment gelöscht!")
                        st.rerun()
                    else:
                        st.error("Fehler beim Löschen")


def _load_assessment_and_show(filepath: str, navigate) -> None:
    """Lädt ein Assessment und zeigt es an."""
    try:
        data = helpers.load_assessment(filepath)
        
        # Lade Daten in Session State
        assessment_dict = data.get("assessment", {})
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
            ai_buerger_interaktion=assessment_dict.get("ai_buerger_interaktion", False),
            dsgvo_personenbezogen=assessment_dict.get("dsgvo_personenbezogen", False),
            dsgvo_sensitive=assessment_dict.get("dsgvo_sensitive", False),
            dsgvo_profiling=assessment_dict.get("dsgvo_profiling", False),
            dsgvo_auto_entscheidung=assessment_dict.get("dsgvo_auto_entscheidung", False),
            dsgvo_drittland=assessment_dict.get("dsgvo_drittland", False),
            dsgvo_datenmenge=assessment_dict.get("dsgvo_datenmenge", "gering"),
            dsgvo_toms=assessment_dict.get("dsgvo_toms", "ja"),
        )
        
        st.session_state.assessment = assessment
        st.session_state.assessment_completed = True
        st.session_state.wizard_step = 0
        
        # Rekonstruiere die Ergebnis-Objekte
        from logic.models import AIActResult, DSGVOResult
        
        ai_act_data = data.get("ai_act_result", {})
        st.session_state.ai_act_result = AIActResult(
            classification=ai_act_data.get("classification", ""),
            reasoning=ai_act_data.get("reasoning", ""),
            requirements=ai_act_data.get("requirements", []),
        )
        
        dsgvo_data = data.get("dsgvo_result", {})
        st.session_state.dsgvo_result = DSGVOResult(
            risk_level=dsgvo_data.get("risk_level", "Niedrig"),
            requires_dsfa=dsgvo_data.get("requires_dsfa", dsgvo_data.get("requires_dpia", False)),
            findings=dsgvo_data.get("findings", []),
        )
        
        st.success("Assessment geladen! Navigiere zur Ergebnisseite...")
        navigate("result")
    
    except Exception as e:
        st.error(f"Fehler beim Laden des Assessments: {e}")


def _load_and_download_pdf(filepath: str) -> None:
    """Lädt ein Assessment und generiert PDF zum Download."""
    try:
        data = helpers.load_assessment(filepath)
        
        # Rekonstruiere Objekte
        from logic.models import AssessmentState, AIActResult, DSGVOResult
        
        assessment_dict = data.get("assessment", {})
        # manuelle Rekonstruktion wie oben, um fehlende Felder abzufangen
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
            ai_buerger_interaktion=assessment_dict.get("ai_buerger_interaktion", False),
            dsgvo_personenbezogen=assessment_dict.get("dsgvo_personenbezogen", False),
            dsgvo_sensitive=assessment_dict.get("dsgvo_sensitive", False),
            dsgvo_profiling=assessment_dict.get("dsgvo_profiling", False),
            dsgvo_auto_entscheidung=assessment_dict.get("dsgvo_auto_entscheidung", False),
            dsgvo_drittland=assessment_dict.get("dsgvo_drittland", False),
            dsgvo_datenmenge=assessment_dict.get("dsgvo_datenmenge", "gering"),
            dsgvo_toms=assessment_dict.get("dsgvo_toms", "ja"),
        )
        
        ai_act_data = data.get("ai_act_result", {})
        ai_act_result = AIActResult(
            classification=ai_act_data.get("classification", ""),
            reasoning=ai_act_data.get("reasoning", ""),
            requirements=ai_act_data.get("requirements", []),
            transparency_requirements=ai_act_data.get("transparency_requirements", []),
        )
        
        dsgvo_data = data.get("dsgvo_result", {})
        dsgvo_result = DSGVOResult(
            risk_level=dsgvo_data.get("risk_level", "Niedrig"),
            requires_dsfa=dsgvo_data.get("requires_dsfa", dsgvo_data.get("requires_dpia", False)),
            findings=dsgvo_data.get("findings", []),
        )
        
        # Generiere PDF
        pdf_data = helpers.generate_pdf_report(assessment, ai_act_result, dsgvo_result)
        
        # Downloade
        filename = f"KI-Assessment_{assessment.projektname.replace(' ', '_')}.pdf"
        st.download_button(
            label="📥 PDF runterladen",
            data=pdf_data,
            file_name=filename,
            mime="application/pdf",
            key="btn_pdf_download_historical"
        )
    
    except ImportError:
        st.error("fpdf2 nicht installiert. Bitte installieren: `pip install fpdf2`")
    except Exception as e:
        st.error(f"Fehler beim PDF-Export: {e}")
