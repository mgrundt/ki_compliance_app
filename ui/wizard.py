"""
Wizard - Interaktive Assessment-Fragebogen.

Der Wizard führt Nutzer durch ein strukturiertes Interview mit Fragen zu:
1. Basisdaten & Rolle (Betreiber)
2. Verbotene Systeme (Art. 5)
3. Hochrisiko-Kriterien (Sicherheitskomponenten, EU-DB, Anhang III)
4. Begrenztes Risiko & Transparenz (Interaktion, Emotionserkennung, Deepfakes)
"""

import streamlit as st
from logic.models import AssessmentState


def show(navigate):
    """
    Rendert die Wizard-Seite (multi-step form).
    """
    
    # Initialisiere Session State falls nicht vorhanden
    if "assessment" not in st.session_state:
        st.session_state.assessment = AssessmentState()
    
    # Sicherstellen, dass alle neuen Attribute existieren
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
        _step_scope_check()
    elif current_step == 1:
        _step_basisdaten_und_rolle()
    elif current_step == 2:
        _step_verbotene_systeme()
    elif current_step == 3:
        _step_hochrisiko()
    elif current_step == 4:
        _step_begrenztes_risiko(navigate)
    
    # Navigation-Buttons
    st.markdown("---")
    _show_navigation_buttons(navigate)


# ============================================================================
# HELPERS & MIGRATION
# ============================================================================

def _ensure_assessment_fields() -> None:
    """Stellt sicher, dass alle neuen Attribute im AssessmentState vorhanden sind."""
    default_values = {
        "projektname": "",
        "fachbereich": "",
        "zweck": "",
        "funktionsweise": "",
        "nutzungsart": "",
        "ai_role_betreiber": False,
        "ai_subliminal_harmful": False,
        "ai_exploits_vulnerability": False,
        "ai_social_scoring": False,
        "ai_biometric_identification": False,
        "ai_is_machine_based": True,
        "ai_is_inferencing": True,
        "ai_exemption_research_or_military": False,
        "ai_is_narrow_auxiliary_task": False,
        "ai_sicherheitskomponente": False,
        "ai_konformitaetsbewertung": False,
        "ai_eu_datenbank_gelistet": False,
        "ai_area_biometry": False,
        "ai_area_critical": False,
        "ai_area_education": False,
        "ai_area_employment": False,
        "ai_area_public_services": False,
        "ai_area_law_enforcement": False,
        "ai_area_migration": False,
        "ai_area_justice": False,
        "ai_nutzer_interaktion": False,
        "ai_emotionserkennung_kategorisierung": False,
        "ai_deepfake": False,
        "ai_texte_oeffentliches_interesse": False,      # Neu aus Leitfaden
        "ai_menschliche_redaktionshoheit": False,       # Neu aus Leitfaden
        "ai_gpai": False,
        "ai_gpai_flops": 0.0,
    }
    assessment = st.session_state.assessment
    for field, default in default_values.items():
        if not hasattr(assessment, field):
            setattr(assessment, field, default)


def _show_progress_bar() -> None:
    steps_total = 5
    current_step = st.session_state.wizard_step + 1
    progress = current_step / steps_total
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.progress(progress)
    with col2:
        st.caption(f"Schritt {current_step} von {steps_total}")


def _validate_basisdaten() -> bool:
    """Validiert die Pflichtfelder des Basisdatenschritts."""
    assessment = st.session_state.assessment
    return bool(assessment.projektname and assessment.projektname.strip())


def _step_scope_check() -> None:
    st.subheader("🧭 Schritt 1: Scope-Gatekeeper")
    st.info("IT-Übersetzung (Art. 3(1)): Ist das System tatsächlich ein KI-System, oder besteht eine Ausnahme?")

    assessment = st.session_state.assessment

    assessment.ai_is_machine_based = st.checkbox(
        "Ist das System maschinengestützt und operiert es mit einer gewissen Autonomie?",
        value=assessment.ai_is_machine_based,
        help="Maschinengestützt bedeutet, dass das System auf Algorithmen basiert und selbstständig Daten verarbeitet."
    )

    assessment.ai_is_inferencing = st.checkbox(
        "Leitet das System aus Eingabedaten Modelle ab, um Vorhersagen, Inhalte oder Entscheidungen zu generieren?",
        value=assessment.ai_is_inferencing,
        help="Inferenz bedeutet, dass das System ein Modell oder Regelwerk nutzt, um aus Daten eine Schlussfolgerung zu ziehen."
    )

    assessment.ai_exemption_research_or_military = st.checkbox(
        "Wird das System ausschließlich für nationale Sicherheit/Militär oder reine wissenschaftliche Forschung vor Markteintritt genutzt?",
        value=assessment.ai_exemption_research_or_military,
        help="Art. 2-Ausnahmen gelten für Systeme, die nur vor Markteintritt oder in einem militärisch/sicherheitsrelevanten Forschungskontext verwendet werden."
    )


# ============================================================================
# SCHRITT 0: BASISDATEN & ROLLE
# ============================================================================

def _step_basisdaten_und_rolle() -> None:
    st.subheader("📝 Schritt 2: Basisdaten & Rolle")
    st.write("Beschreiben Sie das KI-System und definieren Sie die organisatorische Rolle.")
    
    assessment = st.session_state.assessment
    
    assessment.projektname = st.text_input("Name des KI-Systems", value=assessment.projektname)
    if not _validate_basisdaten():
        st.warning("⚠️ Das Feld 'Projektname' darf nicht leer sein. Bitte geben Sie einen Namen für das KI-System ein.")

    assessment.fachbereich = st.text_input("Zuständiger Fachbereich", value=assessment.fachbereich)
    
    assessment.zweck = st.text_area("Worum geht es? (Geschäftszweck)", value=assessment.zweck, height=80)
    assessment.funktionsweise = st.text_area("Wie funktioniert die KI technisch?", value=assessment.funktionsweise, height=80)
    assessment.nutzungsart = st.text_area("Wie wird die KI eingesetzt?", value=assessment.nutzungsart, height=80)
    
    st.markdown("---")
    st.write("**Rolle beim Einsatz des KI-Systems**")
    
    assessment.ai_role_betreiber = st.checkbox(
        "Soll das KI-System in der Rolle als Betreiber (gem. Art. 3 EU KI-Verordnung) genutzt werden?",
        value=assessment.ai_role_betreiber,
        help="Alle anderen Rollen ziehen umfangreiche Dokumentationspflichten nach sich und werden für die Nutzung bei der Stadt Osnabrück nicht zugelassen."
    )


# ============================================================================
# SCHRITT 1: VERBOTENE SYSTEME
# ============================================================================

def _step_verbotene_systeme() -> None:
    st.subheader("🚫 Schritt 3: Verbotene KI-Systeme")
    st.write("Prüfung auf unzulässige Praxen gemäß Art. 5 EU AI Act.")
    
    assessment = st.session_state.assessment
    
    assessment.ai_subliminal_harmful = st.checkbox(
        "1. Beeinflusst das System direkt oder unterschwellig beteiligte Personen in schadhafter Weise?",
        value=assessment.ai_subliminal_harmful
    )
    
    assessment.ai_exploits_vulnerability = st.checkbox(
        "2. Adressiert das System in irgendeiner Weise das Alter oder eine geistige oder körperliche Behinderung in schadhafter Weise?",
        value=assessment.ai_exploits_vulnerability
    )
    
    assessment.ai_social_scoring = st.checkbox(
        "3. Bewertet das System die Vertrauenswürdigkeit einer Person auf Basis ihres Verhaltens oder vorhergesagten Verhaltens?",
        value=assessment.ai_social_scoring
    )
    
    assessment.ai_biometric_identification = st.checkbox(
        "4. Verwendet das System biometrische Daten zur Identifizierung von Personen?",
        value=assessment.ai_biometric_identification
    )
    
    st.info("💡 **Hinweis:** Sollte eine dieser Fragen mit 'Ja' beantwortet werden, darf das System in dieser Form nicht eingesetzt werden.")


# ============================================================================
# SCHRITT 2: HOCHRISIKOSYSTEME
# ============================================================================

def _step_hochrisiko() -> None:
    st.subheader("⚖️ Schritt 4: Hochrisiko-Systeme")
    st.write("Einstufungskriterien gemäß Art. 6, EU-Datenbank und Anhang III.")
    
    assessment = st.session_state.assessment
    
    st.write("**Produkt- & Sicherheitskomponenten (Art. 6 Abs. 1)**")
    assessment.ai_sicherheitskomponente = st.checkbox(
        "1. Soll das System als Sicherheitskomponente für ein Produkt verwendet werden, das den EU-Harmonisierungsrechtsvorschriften unterliegt, oder ist es selbst ein solches Produkt?",
        value=assessment.ai_sicherheitskomponente
    )
    
    assessment.ai_konformitaetsbewertung = st.checkbox(
        "2. Muss das KI-System (als Sicherheitskomponente) einer Konformitätsbewertung durch Dritte unterzogen werden?",
        value=assessment.ai_konformitaetsbewertung
    )
    
    st.markdown("---")
    st.write("**EU-Datenbank**")
    assessment.ai_eu_datenbank_gelistet = st.checkbox(
        "3. Ist das KI-System in der EU-Datenbank für Hochrisiko-KI-Systeme gelistet?",
        value=assessment.ai_eu_datenbank_gelistet
    )
    
    st.markdown("---")
    st.write("**Einsatzbereiche nach Anhang III (Hochrisiko-Indikatoren)**")
    
    col1, col2 = st.columns(2)
    with col1:
        assessment.ai_area_biometry = st.checkbox("a. Biometrische Identifizierung", value=assessment.ai_area_biometry)
        assessment.ai_area_critical = st.checkbox("b. Verwaltung und Betrieb kritischer Infrastrukturen (Verwaltung, Gas, Wasser, Strom)", value=assessment.ai_area_critical)
        assessment.ai_area_education = st.checkbox("c. Allgemeine und berufliche Bildung (Zugang, Bewertung)", value=assessment.ai_area_education)
        assessment.ai_area_employment = st.checkbox("d. Beschäftigung, Personalmanagement und Zugang zu Selbstständigkeit", value=assessment.ai_area_employment)
    with col2:
        assessment.ai_area_public_services = st.checkbox("e. Zugänglichkeit grundlegender privater und öffentlicher Dienste", value=assessment.ai_area_public_services)
        assessment.ai_area_law_enforcement = st.checkbox("f. Strafverfolgung", value=assessment.ai_area_law_enforcement)
        assessment.ai_area_migration = st.checkbox("g. Migration, Asyl und Grenzkontrolle", value=assessment.ai_area_migration)
        assessment.ai_area_justice = st.checkbox("h. Rechtspflege und demokratische Prozesse", value=assessment.ai_area_justice)

    is_annex_3 = any([
        assessment.ai_area_biometry,
        assessment.ai_area_critical,
        assessment.ai_area_education,
        assessment.ai_area_employment,
        assessment.ai_area_public_services,
        assessment.ai_area_law_enforcement,
        assessment.ai_area_migration,
        assessment.ai_area_justice
    ])

    if is_annex_3:
        st.info(
            "Art. 6(3): Self-Downgrading ist möglich, wenn ein hochriskanter Auslöser vorliegt, das System aber eine eng begrenzte Hilfsaufgabe ohne eigene Entscheidungsrelevanz erfüllt."
        )
        assessment.ai_is_narrow_auxiliary_task = st.checkbox(
            "Erfüllt das System NUR vorbereitende oder eng begrenzte Hilfsaufgaben ohne eigene Entscheidungsrelevanz?",
            value=assessment.ai_is_narrow_auxiliary_task,
            help="Diese Frage schützt vor zu leichter Hochrisikoeinstufung: Nur sehr enge Unterstützungsaufgaben können nach Art. 6 Abs. 3 abgemildert werden."
        )


# ============================================================================
# SCHRITT 3: BEGRENZTES RISIKO & SUBMIT
# ============================================================================

def _step_begrenztes_risiko(navigate) -> None:
    st.subheader("🔔 Schritt 5: Begrenztes Risiko & Transparenzpflichten")
    st.write("Spezifische Pflichten nach Art. 50 des EU AI Acts (In Kraft ab August 2026).")
    
    assessment = st.session_state.assessment
    
    # 1. Interaktion
    assessment.ai_nutzer_interaktion = st.checkbox(
        "1. Ist das System für die Interaktion mit natürlichen Personen (Mitarbeitende, Bürger*innen) bestimmt? (z.B. Chatbots)",
        value=assessment.ai_nutzer_interaktion
    )
    
    # 2. Emotionserkennung
    assessment.ai_emotionserkennung_kategorisierung = st.checkbox(
        "2. Ist das System zur Emotionserkennung oder biometrischen Kategorisierung bestimmt?",
        value=assessment.ai_emotionserkennung_kategorisierung
    )
    
    # 3. Deepfakes
    assessment.ai_deepfake = st.checkbox(
        "3. Erzeugt oder manipuliert das System Bild-, Ton- oder Videoinhalte, die als Deepfake eingestuft werden können?",
        value=assessment.ai_deepfake
    )
    
    st.markdown("---")
    st.write("**Veröffentlichungen & Öffentlichkeitsarbeit**")
    
    # 4. Texte öffentlichen Interesses
    assessment.ai_texte_oeffentliches_interesse = st.checkbox(
        "4. Werden mit dem KI-System Texte generiert oder manipuliert, die veröffentlicht werden, um die Öffentlichkeit über Angelegenheiten von öffentlichem Interesse zu informieren? (z.B. Pressemitteilungen, Broschüren, FAQ-Webseiten)",
        value=assessment.ai_texte_oeffentliches_interesse
    )
    
    # Bedingte Frage: Falls Frage 4 JA ist, blenden wir die Frage nach der Redaktionshoheit ein
    if assessment.ai_texte_oeffentliches_interesse:
        st.info("ℹ️ **Prüfung der Ausnahme (Menschliche Kontrolle):**")
        assessment.ai_menschliche_redaktionshoheit = st.checkbox(
            "Werden diese generierten Texte vor der Veröffentlichung umfassend von einem Menschen überarbeitet oder einer redaktionellen Kontrolle unterzogen, bei der eine Person die volle redaktionelle Verantwortung übernimmt?",
            value=assessment.ai_menschliche_redaktionshoheit,
            help="Falls JA, entfällt die Kennzeichnungspflicht für den Bürger, da das Endprodukt als menschliche Schöpfung gilt. Das muss intern dokumentiert werden."
        )
    else:
        # Falls der Haken bei Frage 4 entfernt wird, setzen wir die Ausnahme im Hintergrund zurück
        assessment.ai_menschliche_redaktionshoheit = False
    
    st.markdown("---")
    
    # Validierung und Vorschau vor Absenden
    if not assessment.projektname or not assessment.zweck:
        st.warning("⚠️ Bitte füllen Sie in Schritt 1 mindestens Name und Zweck des Systems aus, um die Bewertung durchzuführen.")
        return
        
    st.markdown("#### 📋 Zusammenfassung der Eingaben")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Name:** {assessment.projektname}")
        st.write(f"**Fachbereich:** {assessment.fachbereich}")
    with col2:
        st.write(f"**Betreiberrolle geplant?** {'Ja' if assessment.ai_role_betreiber else 'Nein'}")
        
    if st.button("🚀 Bewertung durchführen!", use_container_width=True, type="primary"):
        _perform_assessment(navigate)


def _perform_assessment(navigate) -> None:
    from logic.ai_act import classify
    from utils.helpers import save_assessment
    
    assessment = st.session_state.assessment
    
    # AI Act Klassifizierung (die schreiben wir gleich als nächstes um)
    ai_act_result = classify(assessment)
    st.session_state.ai_act_result = ai_act_result
    st.session_state.assessment_completed = True
    
    # Sofortiges Speichern in der neuen SQLite-Datenbank
    save_assessment(assessment, ai_act_result)
    
    st.success("✅ Bewertung abgeschlossen und in der SQLite DB gespeichert!")
    st.balloons()
    navigate("result")


# ============================================================================
# NAVIGATION
# ============================================================================

def _show_navigation_buttons(navigate) -> None:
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
        is_last_step = st.session_state.wizard_step == 4
        can_continue = True
        if st.session_state.wizard_step == 1:
            can_continue = _validate_basisdaten()

        if not is_last_step:
            if st.button("Weiter ➡️", use_container_width=True, key="btn_wizard_next", disabled=not can_continue):
                st.session_state.wizard_step += 1
                st.rerun()