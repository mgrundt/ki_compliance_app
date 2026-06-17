"""
EU AI Act - Klassifizierungslogik (Osnabrück Implementation).

Dieses Modul implementiert die regelbasierte Klassifizierung eines KI-Systems
nach dem EU AI Act und den spezifischen Regulierungsanforderungen der Stadt Osnabrück.

Klassifizierungs-Hierarchie (aufsteigend in Strenge):
1. VERBOTEN: 4 explizite Ausschlusskriterien (Art. 5 EU AI Act)
2. HOCHRISIKO: Hohe-Impact-Systeme in sensiblen Bereichen
3. BEGRENZT: Transparenzpflichten (Art. 52 EU AI Act)
4. GERING: Alle übrigen Systeme

Alle Klassifizierungen sind DETERMINISTISCH und DOKUMENTIERT.

Referenz: EU AI Act (2024/1689) + Osnabrück Governance Framework
"""

from logic.models import (
    AssessmentState, 
    AIActResult, 
    RiskClass, 
    TransparencyRequirement
)


def classify(assessment: AssessmentState) -> AIActResult:
    """
    Klassifiziert ein KI-System nach EU AI Act (Osnabrück Standard).
    
    Args:
        assessment: AssessmentState mit den Benutzereingaben
    
    Returns:
        AIActResult mit Klassifizierung, Begründung und Anforderungen
    
    Hinweis:
        Diese Funktion ruft intern calculate_ai_act_risk() zu Kompatibilität auf.
        Moderne Implementierung sollte calculate_ai_act_risk() direktiv verwenden.
    """
    risk_class, transparencies = calculate_ai_act_risk(assessment)
    
    # Konvertiere zu klassischem AIActResult für Rückwärtskompatibilität
    return _risk_class_to_air_act_result(assessment, risk_class, transparencies)


def calculate_ai_act_risk(assessment: AssessmentState) -> tuple:
    """
    Berechnet die Risikoklasse und Transparenzpflichten gemäß EU AI Act.
    
    Args:
        assessment: AssessmentState mit den Benutzereingaben
    
    Returns:
        Tuple: (RiskClass, List[TransparencyRequirement])
        - RiskClass: VERBOTEN, HOCHRISIKO, BEGRENZT oder GERING
        - List[TransparencyRequirement]: Konkrete Transparenzpflichten für den Fachbereich
    
    Ablauf:
        1. Prüfe auf verbotene Praktiken (Art. 5, Abs. 1)
        2. Prüfe auf Hochrisiko-Indikatoren
        3. Prüfe auf Transparenz-Anforderungen
        4. Sonst: Geringes Risiko
    """
    
    # ========== EBENE 1: VERBOTENE SYSTEME ==========
    # Ref: EU AI Act Art. 5 - Untersagen von KI-Praktiken mit unannehmbarem Risiko
    prohibited_reasons = _check_prohibited_practices(assessment)
    if prohibited_reasons:
        transparencies = []  # Verbotene Systeme haben keine Transparenzpflichten, sie sind nicht zulässig
        return RiskClass.VERBOTEN, transparencies
    
    # ========== EBENE 2: HOCHRISIKO-SYSTEME ==========
    # Ref: EU AI Act Art. 6 - Liste der Hochrisiko-KI-Systeme
    high_risk_indicators = _check_high_risk(assessment)
    if high_risk_indicators:
        transparencies = _get_transparency_requirements_for_high_risk(assessment)
        return RiskClass.HOCHRISIKO, transparencies
    
    # ========== EBENE 3: BEGRENZTES RISIKO (TRANSPARENZPFLICHTEN) ==========
    # Ref: EU AI Act Art. 52 - Transparenzanforderungen
    transparencies = _get_transparency_requirements(assessment)
    if transparencies:
        return RiskClass.BEGRENZT, transparencies
    
    # ========== EBENE 4: GERINGES RISIKO ==========
    return RiskClass.GERING, []


# ============================================================================
# VERBOTENE PRAKTIKEN (EU AI Act Art. 5)
# ============================================================================

def _check_prohibited_practices(assessment: AssessmentState) -> list:
    """
    Prüft auf 4 kategorische Verbote nach EU AI Act Art. 5.
    
    Verbotene Praktiken:
    1. Unterschwellige oder direkte Schädigung durch psychologische/physische Effekte
    2. Ausnutzung von Alter, Behinderung (geistig/körperlich)
    3. Bewertung der Vertrauenswürdigkeit basierend auf Verhalten oder Vorhersagen
    4. Biometrische Identifizierung (Echtzeit-Erfassung öffentlicher Orte)
    
    Returns:
        Liste der verletzten Verbote (leer = keine Verstöße)
    """
    violations = []
    
    # Rollenkontrolle: nur Betreiber zulässig
    if not assessment.ai_role_betreiber:
        violations.append("System wird nicht als Betreiber eingesetzt")
    
    # (1) Unterschwellige Schädigung
    if assessment.ai_subliminal_harmful:
        violations.append("Unterschwellige oder schadhafte Beeinflussung von Personen")
    
    # (2) Ausnutzung von Alter/Behinderung
    if assessment.ai_exploits_vulnerability:
        violations.append("Ausnutzung von Alter, geistiger oder körperlicher Behinderung")
    
    # (3) Social Scoring / Vertrauensbewertung
    if assessment.ai_social_scoring:
        violations.append("Social Scoring / Bewertung der Vertrauenswürdigkeit")
    
    # (4) Biometrische Identifizierung
    if assessment.ai_biometric_identification:
        violations.append("Biometrische Identifikation/Erkennung ohne Einwilligung")
    
    return violations


def _get_prohibition_reason(violations: list) -> str:
    """Generiert Begründung für Verbot."""
    if not violations:
        return "Das System nutzt unzulässige KI-Praktiken nach EU AI Act Art. 5."
    return f"Verletzung(en): {'; '.join(violations)}"


# ============================================================================
# HOCHRISIKO-SYSTEME (EU AI Act Art. 6)
# ============================================================================

def _check_high_risk(assessment: AssessmentState) -> list:
    """
    Prüft auf Hochrisiko-Indikatoren nach EU AI Act Art. 6.
    
    Ein System ist HOCHRISIKO, wenn es:
    
    A) Als reguliertes Produkt unter EU-Harmonisierungsvorschriften fällt:
       - Sicherheitskomponente mit Konformitätsbewertung erforderlich
    
    B) In kritischen Bereichen eingesetzt wird:
       - Biometrische Identifizierung/Kategorisierung (öffentliche Orte)
       - Kritische Infrastruktur (Wasser, Strom, Gas, Verwaltung)
       - Bildung und Berufsausbildung
       - Beschäftigung und Personalmanagement
       - Kreditwürdigkeit und Versicherungen
       - Strafverfolgung und Justiz
       - Migration, Asyl, Grenzmanagement
    
    C) Mit hoher Impact auf Grundrechte eingesetzt wird:
       - Automatisierte Entscheidungen mit Rechtswirkung über sensible Daten
       - Profiling mit sensiblen Daten
    
    Returns:
        Liste der identifizierten Hochrisiko-Gründe (leer = kein HR)
    """
    indicators = []
    
    # === BEREICH: KRITISCHE INFRASTRUKTUR ===
    if assessment.ai_kritische_infra or assessment.ai_area_critical:
        indicators.append("Kritische Infrastruktur (Wasser, Strom, Gas, Verwaltung)")
    
    # === BEREICH: AUTOMATISIERTE ENTSCHEIDUNGEN MIT RECHTSWIRKUNG ===
    if assessment.ai_rechtswirkung and assessment.dsgvo_personenbezogen:
        indicators.append("Automatisierte Entscheidungsfindung mit Rechtswirkung über Personen")
    
    if assessment.ai_rechtswirkung and assessment.dsgvo_sensitive:
        indicators.append("Automatisierte Entscheidung mit Rechtswirkung über sensible Daten")
    
    # === BEREICH: BIOMETRISCHE ERKENNUNG ===
    if assessment.ai_biometrie or assessment.ai_area_biometry:
        if assessment.ai_buerger_interaktion:
            indicators.append("Biometrische Kategorisierung / Identifizierung mit Bürgerinteraktion")
        else:
            indicators.append("Biometrische Systeme (Art. 6 Abs. 1)")
    
    # === BEREICH: PROFILING MIT SENSIBLEN DATEN ===
    if assessment.dsgvo_profiling and assessment.dsgvo_sensitive:
        indicators.append("Profiling mit sensiblen persönlichen Daten")
    
    # weitere Hochrisiko-Bereiche aus assessment.ai_area_*
    if assessment.ai_area_education:
        indicators.append("Einsatz im Bildungsbereich")
    if assessment.ai_area_employment:
        indicators.append("Einsatz im Bereich Beschäftigung/HR")
    if assessment.ai_area_public_services:
        indicators.append("Einsatz in öffentlichen Diensten/Kreditwürdigkeit")
    if assessment.ai_area_law_enforcement:
        indicators.append("Einsatz in Strafverfolgung/Justiz")
    if assessment.ai_area_migration:
        indicators.append("Einsatz in Migration/Asyl/Grenzmanagement")
    if assessment.ai_area_justice:
        indicators.append("Einsatz in Rechtspflege")
    
    return indicators


def _get_high_risk_requirements_from_assessment(assessment: AssessmentState) -> list:
    """
    Generiert konkrete Anforderungen für Hochrisiko-Systeme.
    
    Pflichten für HOCHRISIKO-Systeme:
    - Risikomanagement-System (Art. 9)
    - Technische Dokumentation (Art. 11)
    - DPIA/DSFA durchführen
    - Qualitätssicherung
    - Humane Überwachung
    """
    requirements = [
        "[ERFORDERLICH] Risikomanagement-System nach Art. 9 EU AI Act implementieren",
        "[ERFORDERLICH] Technische Dokumentation nach Art. 11 EU AI Act erstellen und aktualisieren",
        "[ERFORDERLICH] Datenschutz-Folgenabschätzung (DSFA) nach Art. 35 DSGVO durchführen",
        "[ERFORDERLICH] QS-Maßnahmen und Audit-Trail dokumentieren",
        "[ERFORDERLICH] Menschliche Überwachung (Human-in-the-Loop) vorsehen",
    ]
    
    if assessment.ai_rechtswirkung:
        requirements.append("[ERFORDERLICH] Recht auf menschliche Überprüfung und Beschwerde gewährleisten")
    
    if assessment.ai_biometrie:
        requirements.append("[ERFORDERLICH] Bias-Testing durchführen (besonders für marginalisierte Gruppen)")
        requirements.append("[ERFORDERLICH] Genauigkeit und Fehlerquoten dokumentieren und veröffentlichen")
    
    if assessment.dsgvo_personenbezogen:
        requirements.append("[ERFORDERLICH] Transparenzmaßnahmen gem. Art. 13/14 DSGVO")
    
    return requirements


# ============================================================================
# TRANSPARENZPFLICHTEN (EU AI Act Art. 52 + Osnabrück Standard)
# ============================================================================

def _get_transparency_requirements(assessment: AssessmentState) -> list[TransparencyRequirement]:
    """
    Bestimmt Transparenzpflichten nach EU AI Act Art. 52.
    
    Transparenzpflicht besteht, wenn:
    
    1. INTERAKTION MIT NATÜRLICHEN PERSONEN:
       - Nutzer müssen wissen, dass sie mit KI kommunizieren
    
    2. EMOTIONSERKENNUNG / BIOMETRISCHE KATEGORISIERUNG:
       - Nutzer müssen über diese Nutzung informiert werden
    
    3. DEEPFAKES (Bild, Ton, Video):
       - KI-erzeugte Inhalte müssen gekennzeichnet sein
    
    Returns:
        Liste von TransparencyRequirement-Objekten
    """
    requirements = []
    
    # === (1) INTERAKTION MIT PERSONEN ===
    if assessment.ai_buerger_interaktion:
        requirements.append(TransparencyRequirement(
            category="Interaktion mit natürlichen Personen",
            requirement="Nutzer müssen klar erkennen, dass sie mit einem KI-System interagieren (Art. 52 Abs. 1)",
            mandatory=True
        ))
    
    # === (2) EMOTIONSERKENNUNG / BIOMETRISCHE KATEGORISIERUNG ===
    if assessment.dsgvo_sensitive and assessment.dsgvo_personenbezogen:
        requirements.append(TransparencyRequirement(
            category="Emotionserkennung / Sensitive Data",
            requirement="Nutzer müssen informiert werden, wenn das System sensible Daten verarbeitet oder Emotionen erkennt",
            mandatory=True
        ))
    
    # === (3) AUTOMATISIERTE RECHTSENTSCHEIDUNGEN ===
    if assessment.ai_rechtswirkung:
        requirements.append(TransparencyRequirement(
            category="Automatisierte Rechtsfolgen",
            requirement="Transparente Erklärung der KI-Entscheidungslogik gemäß Art. 52 Abs. 2",
            mandatory=True
        ))
    
    # === DSGVO TRANSPARENZPFLICHT (Art. 13/14) ===
    if assessment.dsgvo_personenbezogen:
        requirements.append(TransparencyRequirement(
            category="Datenschutz-Informationen",
            requirement="Datenschutzerklärung mit KI-spezifischen Informationen gemäß Art. 13/14 DSGVO",
            mandatory=True
        ))
    
    return requirements


def _get_transparency_requirements_for_high_risk(assessment: AssessmentState) -> list[TransparencyRequirement]:
    """
    Transparenzpflichten für HOCHRISIKO-Systeme (zusätzlich zu normalen TP).
    
    Hochrisiko-Systeme haben erhöhte Transparenzanforderungen.
    """
    return _get_transparency_requirements(assessment)


# ============================================================================
# ALLGEMEINE ZWECKZWECKE (GPAI) - SONDERFALL
# ============================================================================

def _check_gpai_systemic_risk(assessment: AssessmentState) -> bool:
    """
    Prüft auf systemisches Risiko bei General Purpose AI (GPAI).
    
    Systemisches Risiko liegt vor, wenn:
    - Trainings-Rechenkapazität > 10^25 FLOPS
    - Oder: EU-Warnmeldung für systemisches Risiko
    
    Für GPAI-Systeme mit systemischem Risiko gelten zusätzliche Regeln.
    
    Aktuell: Nicht im Assessment-Formular abgefragt.
    """
    # TODO: Wenn GPAI-Status im Assessment vorhanden → hier abfragen
    return False


# ============================================================================
# HILFSFUNKTION: KONVERTIERUNG ZUM KLASSISCHEN AIActResult
# ============================================================================

def _risk_class_to_air_act_result(
    assessment: AssessmentState,
    risk_class: RiskClass,
    transparencies: list[TransparencyRequirement]
) -> AIActResult:
    """
    Konvertiert die neue RiskClass-Struktur zum klassischen AIActResult.
    
    Dies ist für Rückwärtskompatibilität mit existierendem Code nötig.
    """
    
    if risk_class == RiskClass.VERBOTEN:
        violations = _check_prohibited_practices(assessment)
        reason_text = "; ".join(violations) if violations else "Unbekanntes Verbot"
        return AIActResult(
            classification="Verboten",
            risk_class=risk_class,
            reasoning=f"Verbotenes System: {reason_text}",
            requirements=[
                "[KRITISCH] Dieses System ist gemäß EU AI Act und Osnabrück Governance nicht zulässig.",
                "[KRITISCH] Die Anwendung muss sofort gestoppt werden.",
                "[AKTION] Kontaktieren Sie die juristische Fachabteilung und den Datenschutzbeauftragten.",
            ],
            transparency_requirements=[]
        )
    
    elif risk_class == RiskClass.HOCHRISIKO:
        high_risk_indicators = _check_high_risk(assessment)
        high_risk_reqs = _get_high_risk_requirements_from_assessment(assessment)
        
        return AIActResult(
            classification="Hochrisiko",
            risk_class=risk_class,
            reasoning=f"{assessment.projektname} ist ein Hochrisiko-System. Indikatoren: {'; '.join(high_risk_indicators)}",
            requirements=high_risk_reqs,
            transparency_requirements=transparencies
        )
    
    elif risk_class == RiskClass.BEGRENZT:
        transp_summaries = [f"- {t.category}: {t.requirement}" for t in transparencies]
        
        return AIActResult(
            classification="Transparenzpflicht",
            risk_class=risk_class,
            reasoning=f"Das System unterliegt Transparenzpflichten nach EU AI Act Art. 52.",
            requirements=[
                "[ERFORDERLICH] Transparenzpflichten umsetzen",
                "[ERFORDERLICH] Nutzer aufklären",
            ] + transp_summaries,
            transparency_requirements=transparencies
        )
    
    else:  # GERING
        return AIActResult(
            classification="Minimales Risiko",
            risk_class=risk_class,
            reasoning="Das System fällt in keine Hochrisiko-Kategorie gemäß EU AI Act.",
            requirements=[],
            transparency_requirements=[]
        )


# ============================================================================
# LEGACY-FUNKTIONEN (Rückwärtskompatibilität)
# ============================================================================

def _is_prohibited(assessment: AssessmentState) -> bool:
    """Legacy-Wrapper für _check_prohibited_practices."""
    return bool(_check_prohibited_practices(assessment))


def _get_prohibition_reason_legacy(assessment: AssessmentState) -> str:
    """Legacy-Wrapper."""
    violations = _check_prohibited_practices(assessment)
    return _get_prohibition_reason(violations)


def _is_high_risk(assessment: AssessmentState) -> bool:
    """Legacy-Wrapper für _check_high_risk."""
    return bool(_check_high_risk(assessment))


def _get_high_risk_reasons(assessment: AssessmentState) -> list:
    """Legacy-Wrapper."""
    return _check_high_risk(assessment)
