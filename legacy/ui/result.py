"""
Result - Anzeige der Bewertungsergebnisse.

Diese Seite präsentiert die Ergebnisse des KI-Compliance-Assessments:
- EU AI Act Klassifizierung
- Konkrete Anforderungen und Handlungsempfehlungen
- Speichern & PDF-Export
"""

import streamlit as st
from datetime import datetime
from utils import helpers, legal_sources


# Dunkelblaue Farbpalette (abgestimmt auf PDF und Streamlit-Theme)
_CLASSIFICATION_STYLES = {
    "Verboten": ("#001a33", "#dce8f5"),
    "Hochrisiko": ("#003366", "#e6eef5"),
    "Transparenzpflicht": ("#004080", "#eef5fc"),
    "Minimales Risiko": ("#005599", "#f0f6fc"),
    "Geringes Risiko": ("#005599", "#f0f6fc"),
}


def _render_classification_banner(classification: str, title: str, *, compact: bool = False) -> None:
    """Zeigt eine Klassifizierung in der dunkelblauen Corporate-Farbe statt Rot/Orange."""
    accent, background = _CLASSIFICATION_STYLES.get(classification, ("#003366", "#eef5fc"))
    padding = "0.75rem 1rem" if compact else "1rem 1.25rem"
    font_size = "1rem" if compact else "1.35rem"
    st.markdown(
        f"""
        <div style="
            background-color: {background};
            color: {accent};
            padding: {padding};
            border-radius: 0.5rem;
            border-left: 5px solid {accent};
            font-weight: 600;
            font-size: {font_size};
            margin: 0.5rem 0;
        ">
            {title}
        </div>
        """,
        unsafe_allow_html=True,
    )


def show(navigate):
    """
    Rendert die Ergebnisseite.
    
    Args:
        navigate: Funktion zum Navigieren zwischen Seiten
    """
    
    # Prüfe, ob Assessment vorliegt
    if not st.session_state.get("assessment_completed"):
        st.error("❌ Kein abgeschlossenes Assessment vorhanden.")
        st.info("Bitte führen Sie zunächst einen Wizard durch.")
        if st.button("Zurück zum Dashboard"):
            navigate("dashboard")
        return
    
    # Hole Daten aus Session State
    assessment = st.session_state.assessment
    ai_act_result = st.session_state.ai_act_result
    
    # Header
    st.title("📊 Bewertungsergebnisse")
    st.markdown("---")
    
    # Kurzzusammenfassung oben
    _show_executive_summary(assessment, ai_act_result)
    
    st.markdown("---")
    
    # Detaillierte Ergebnisse
    _show_ai_act_results(ai_act_result)
    
    st.markdown("---")
    
    # Handlungsempfehlungen
    _show_recommendations(assessment, ai_act_result)
    
    st.markdown("---")
    
    # Abschließende Beurteilung (vor Speichern/PDF)
    final_assessment_complete = _show_final_assessment(assessment)
    
    st.markdown("---")
    
    # Navigation
    _show_result_navigation(navigate, final_assessment_complete)


# ============================================================================
# EXECUTIVE SUMMARY
# ============================================================================

def _show_executive_summary(assessment, ai_act_result) -> None:
    """Zeigt eine kurze Executive Summary."""
    st.subheader("📋 Zusammenfassung")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            label="System",
            value=assessment.projektname,
        )
    
    with col2:
        classification = ai_act_result.classification
        _render_classification_banner(
            classification,
            f"AI Act: {classification}",
            compact=True,
        )


# ============================================================================
# EU AI ACT ERGEBNISSE
# ============================================================================

def _show_ai_act_results(ai_act_result) -> None:
    """Zeigt die EU AI Act Ergebnisse."""
    st.subheader("⚖️ EU AI Act - Klassifizierung")
    
    # Klassifizierung prominent anzeigen
    classification = ai_act_result.classification
    _render_classification_banner(classification, classification)
    
    # Begründung
    st.markdown(f"**Begründung:**")
    st.write(ai_act_result.reasoning)
    
    # Anforderungen
    if ai_act_result.requirements:
        st.markdown(f"**Anforderungen ({len(ai_act_result.requirements)}):**")
        for i, req in enumerate(ai_act_result.requirements, 1):
            st.write(f"{i}. {req}")
    else:
        st.write("✅ Keine spezifischen Anforderungen")

    st.markdown("---")
    legal_sources.render_classification_sources(classification)


# ============================================================================
# HANDLUNGSEMPFEHLUNGEN
# ============================================================================

def _show_recommendations(assessment, ai_act_result) -> None:
    """Zeigt konkrete Handlungsempfehlungen basierend auf den Ergebnissen."""
    st.subheader("🎯 Handlungsempfehlungen")
    
    recommendations = []
    
    # === EU AI ACT EMPFEHLUNGEN ===
    if ai_act_result.classification == "Verboten":
        recommendations.append(
            ("🚫 KRITISCH", "System-Evaluierung erforderlich",
            "Das System ist in der aktuellen Form nicht zulässig. "
            "Kontaktieren Sie Ihre Compliance/Rechtsabteilung sofort.")
        )
    
    if ai_act_result.requirements:
        for req in ai_act_result.requirements:
            if "[ERFORDERLICH]" in req:
                recommendations.append(
                    ("⚠️ ERFORDERLICH", "Maßnahme: EU AI Act", req.replace("[ERFORDERLICH]", "").strip())
                )
            elif "[EMPFEHLUNG]" in req:
                recommendations.append(
                    ("💡 EMPFEHLUNG", "Maßnahme: EU AI Act", req.replace("[EMPFEHLUNG]", "").strip())
                )
            elif "[WICHTIG]" in req:
                recommendations.append(
                    ("⚠️ WICHTIG", "Maßnahme: EU AI Act", req.replace("[WICHTIG]", "").strip())
                )
    
    # Anzeigen
    if recommendations:
        for priority, category, text in recommendations:
            with st.expander(f"{priority} — {category}"):
                st.write(text)
    else:
        st.info("Keine kritischen Handlungsempfehlungen")


# ============================================================================
# ABSCHLIESSENDE BEURTEILUNG
# ============================================================================

def _show_final_assessment(assessment) -> bool:
    """Eingabefelder für die fachliche Gesamtbeurteilung vor Speichern und PDF-Export."""
    st.subheader("✍️ Abschließende Beurteilung")
    st.info(
        "Ergänzen Sie hier die abschließende fachliche Beurteilung auf Basis der automatischen "
        "Klassifizierung. **Beide Felder sind Pflicht** und werden beim Speichern und im PDF-Protokoll festgehalten."
    )

    assessment.abschliessende_beurteilung = st.text_area(
        "Begründung der abschließenden Beurteilung *",
        value=assessment.abschliessende_beurteilung or "",
        height=150,
        placeholder=(
            "z. B. Zusammenfassung der Risikoeinstufung, Abwägung im Fachkontext, "
            "Einordnung für den Fachbereich …"
        ),
        key="final_assessment_reason",
    )
    assessment.abschliessende_massnahmen = st.text_area(
        "Geplante bzw. erforderliche Maßnahmen *",
        value=assessment.abschliessende_massnahmen or "",
        height=150,
        placeholder=(
            "z. B. Transparenzhinweise, Freigabeprozess, Schulungen, "
            "technische Anpassungen, Eskalation an Rechtsabteilung …"
        ),
        key="final_assessment_measures",
    )

    complete, missing = helpers.get_final_assessment_status(assessment)
    if not complete:
        st.warning("Noch ausstehend: " + ", ".join(missing))
    return complete


# ============================================================================
# NAVIGATION
# ============================================================================

def _show_result_navigation(navigate, final_assessment_complete: bool) -> None:
    """Navigations-Buttons auf der Ergebnisseite."""
    
    assessment = st.session_state.assessment
    ai_act_result = st.session_state.ai_act_result
    
    # === SPEICHERN & EXPORT ===
    st.subheader("💾 Speichern & Exportieren")

    if not final_assessment_complete:
        st.caption(
            "Speichern und PDF-Export stehen erst nach vollständiger abschließender Beurteilung zur Verfügung."
        )
    
    col_save, col_pdf = st.columns(2)
    
    with col_save:
        if st.button(
            "💾 Assessment speichern",
            use_container_width=True,
            key="btn_save_assessment",
            disabled=not final_assessment_complete,
        ):
            try:
                helpers.save_assessment(assessment, ai_act_result)
                st.success("✅ Assessment gespeichert!")
            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"❌ Fehler beim Speichern: {e}")
    
    with col_pdf:
        try:
            pdf_data = None
            if final_assessment_complete:
                pdf_data = helpers.generate_pdf_report(assessment, ai_act_result)
            filename = f"KI-Assessment_{assessment.projektname.replace(' ', '_')}.pdf"
            
            st.download_button(
                label="📥 PDF herunterladen",
                data=pdf_data or b"",
                file_name=filename,
                mime="application/pdf",
                use_container_width=True,
                key="btn_download_pdf",
                disabled=not final_assessment_complete,
            )
        except ImportError:
            st.warning("⚠️ fpdf2 nicht installiert. Bitte installieren: `pip install fpdf2`")
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"❌ Fehler beim PDF-Export: {e}")
    
    st.markdown("---")
    
    # === NAVIGATION ===
    st.subheader("🔄 Navigation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Neues Assessment", use_container_width=True, key="btn_new_assessment_from_result"):
            st.session_state.assessment_completed = False
            st.session_state.wizard_step = 0
            navigate("dashboard")
    
    with col2:
        if st.button("✏️ Bearbeiten", use_container_width=True, key="btn_edit_assessment"):
            st.session_state.wizard_step = 0
            navigate("wizard")
    
    with col3:
        if st.button("🏠 Zur Startseite", use_container_width=True, key="btn_home_from_result"):
            navigate("dashboard")
    
    # Footer
    st.markdown("---")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.caption(f"Assessment '{assessment.projektname}' | {timestamp} | Schema v1.0")
