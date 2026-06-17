"""
Result - Anzeige der Bewertungsergebnisse.

Diese Seite präsentiert die Ergebnisse des KI-Compliance-Assessments:
- EU AI Act Klassifizierung
- DSGVO Risikoanalyse
- Konkrete Anforderungen und Handlungsempfehlungen
- Speichern & PDF-Export
"""

import streamlit as st
from datetime import datetime
from utils import helpers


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
    dsgvo_result = st.session_state.dsgvo_result
    
    # Header
    st.title("📊 Bewertungsergebnisse")
    st.markdown("---")
    
    # Kurzzusammenfassung oben
    _show_executive_summary(assessment, ai_act_result, dsgvo_result)
    
    st.markdown("---")
    
    # Detaillierte Ergebnisse
    col_ai, col_dsgvo = st.columns(2)
    
    with col_ai:
        _show_ai_act_results(ai_act_result)
    
    with col_dsgvo:
        _show_dsgvo_results(dsgvo_result)
    
    st.markdown("---")
    
    # Handlungsempfehlungen
    _show_recommendations(assessment, ai_act_result, dsgvo_result)
    
    st.markdown("---")
    
    # Navigation
    _show_result_navigation(navigate)


# ============================================================================
# EXECUTIVE SUMMARY
# ============================================================================

def _show_executive_summary(assessment, ai_act_result, dsgvo_result) -> None:
    """Zeigt eine kurze Executive Summary."""
    st.subheader("📋 Zusammenfassung")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="System",
            value=assessment.projektname,
        )
    
    with col2:
        # Farbe basierend auf Classification
        classification = ai_act_result.classification
        if classification == "Verboten":
            st.error(f"**AI Act:** {classification}")
        elif classification == "Hochrisiko":
            st.warning(f"**AI Act:** {classification}")
        elif classification == "Transparenzpflicht":
            st.info(f"**AI Act:** {classification}")
        else:
            st.success(f"**AI Act:** {classification}")
    
    with col3:
        # Farbe basierend auf DSGVO Risk Level
        risk_level = dsgvo_result.risk_level
        if risk_level == "Hoch":
            st.error(f"**DSGVO Risk:** {risk_level}")
        elif risk_level == "Mittel":
            st.warning(f"**DSGVO Risk:** {risk_level}")
        else:
            st.success(f"**DSGVO Risk:** {risk_level}")
    
    with col4:
        dsfa_text = "JA - erforderlich" if dsgvo_result.requires_dsfa else "NEIN"
        if dsgvo_result.requires_dsfa:
            st.warning(f"**DSFA:** {dsfa_text}")
        else:
            st.success(f"**DSFA:** {dsfa_text}")


# ============================================================================
# EU AI ACT ERGEBNISSE
# ============================================================================

def _show_ai_act_results(ai_act_result) -> None:
    """Zeigt die EU AI Act Ergebnisse."""
    st.subheader("⚖️ EU AI Act - Klassifizierung")
    
    # Klassifizierung prominent anzeigen
    classification = ai_act_result.classification
    
    if classification == "Verboten":
        st.error(f"### 🚫 {classification}", icon="⛔")
    elif classification == "Hochrisiko":
        st.warning(f"### ⚠️ {classification}")
    elif classification == "Transparenzpflicht":
        st.info(f"### 📢 {classification}")
    else:
        st.success(f"### ✅ {classification}")
    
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


# ============================================================================
# DSGVO ERGEBNISSE
# ============================================================================

def _show_dsgvo_results(dsgvo_result) -> None:
    """Zeigt die DSGVO Risikoanalyse Ergebnisse."""
    st.subheader("🔒 DSGVO - Risikoanalyse")
    
    # Risk Level
    risk_level = dsgvo_result.risk_level
    
    if risk_level == "Hoch":
        st.error(f"### Risikolevel: {risk_level}", icon="🔴")
    elif risk_level == "Mittel":
        st.warning(f"### Risikolevel: {risk_level}", icon="🟡")
    else:
        st.success(f"### Risikolevel: {risk_level}", icon="🟢")
    
    # DSFA-Erfordernis
    if dsgvo_result.requires_dsfa:
        st.warning(
            "**Datenschutz-Folgenabschätzung (DSFA) erforderlich** gemäß Art. 35 DSGVO",
            icon="⚠️"
        )
    else:
        st.info(
            "Datenschutz-Folgenabschätzung wird nicht explizit erforderlich, "
            "kann aber trotzdem sinnvoll sein"
        )
    
    # Findings
    if dsgvo_result.findings:
        st.markdown(f"**Erkenntnisse ({len(dsgvo_result.findings)}):**")
        for finding in dsgvo_result.findings:
            st.write(f"• {finding}")


# ============================================================================
# HANDLUNGSEMPFEHLUNGEN
# ============================================================================

def _show_recommendations(assessment, ai_act_result, dsgvo_result) -> None:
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
    
    # === DSGVO EMPFEHLUNGEN ===
    if dsgvo_result.risk_level == "Hoch":
        recommendations.append(
            ("🔴 HOCH-RISIKO", "Datenschutz", 
            "Durchführung einer Datenschutz-Folgenabschätzung (DSFA) dringend erforderlich")
        )
    
    if dsgvo_result.requires_dsfa:
        recommendations.append(
            ("⚠️ DSFA", "Datenschutz",
            "Gemäß Art. 35 DSGVO eine Datenschutz-Folgenabschätzung durchführen und dokumentieren")
        )
    
    for finding in dsgvo_result.findings:
        if "[ERFORDERLICH]" in finding:
            recommendations.append(
                ("⚠️ ERFORDERLICH", "Maßnahme: DSGVO", finding.replace("[ERFORDERLICH]", "").strip())
            )
        elif "[WARNUNG]" in finding:
            recommendations.append(
                ("⚠️ WARNUNG", "Maßnahme: DSGVO", finding.replace("[WARNUNG]", "").strip())
            )
    
    # Anzeigen
    if recommendations:
        for priority, category, text in recommendations:
            with st.expander(f"{priority} — {category}"):
                st.write(text)
    else:
        st.success("✅ Keine kritischen Handlungsempfehlungen")


# ============================================================================
# NAVIGATION
# ============================================================================

def _show_result_navigation(navigate) -> None:
    """Navigations-Buttons auf der Ergebnisseite."""
    
    assessment = st.session_state.assessment
    ai_act_result = st.session_state.ai_act_result
    dsgvo_result = st.session_state.dsgvo_result
    
    # === SPEICHERN & EXPORT ===
    st.subheader("💾 Speichern & Exportieren")
    
    col_save, col_pdf = st.columns(2)
    
    with col_save:
        if st.button("💾 Assessment speichern", use_container_width=True, key="btn_save_assessment"):
            try:
                filepath = helpers.save_assessment(assessment, ai_act_result, dsgvo_result)
                st.success(f"✅ Assessment gespeichert!")
                st.caption(f"Datei: {filepath}")
            except Exception as e:
                st.error(f"❌ Fehler beim Speichern: {e}")
    
    with col_pdf:
        try:
            pdf_data = helpers.generate_pdf_report(assessment, ai_act_result, dsgvo_result)
            filename = f"KI-Assessment_{assessment.projektname.replace(' ', '_')}.pdf"
            
            st.download_button(
                label="📥 PDF herunterladen",
                data=pdf_data,
                file_name=filename,
                mime="application/pdf",
                use_container_width=True,
                key="btn_download_pdf"
            )
        except ImportError:
            st.warning("⚠️ fpdf2 nicht installiert. Bitte installieren: `pip install fpdf2`")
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
