"""
DSGVO - Datenschutz-Risikoanalyse.

Dieses Modul implementiert eine strukturierte Risikoanalyse nach
der EU-Datenschutzgrundverordnung (DSGVO / GDPR).

Wichtig:
- Dies ist KEINE rechtliche Beratung, sondern technische Risikobewertung.
- Eine echte DSFA (Art. 35 DSGVO) muss von Juristen/Datenschützern gemacht werden.
- Diese Funktion identifiziert Risikoindikationen.
"""

from logic.models import AssessmentState, DSGVOResult


def assess(assessment: AssessmentState) -> DSGVOResult:
    """
    Führt eine strukturierte DSGVO-Risikoanalyse durch.
    
    Args:
        assessment: AssessmentState mit den Benutzereingaben
    
    Returns:
        DSGVOResult mit Risikolevel, DSFA-Erfordernis und Erkenntnissen
    
    Ablauf:
        1. Bestimme das aggregierte Risikolevel (Hoch/Mittel/Niedrig)
        2. Prüfe, ob eine DSFA wahrscheinlich erforderlich ist
        3. Generiere konkrete Findings zur Begründung
    """
    
    # Schritt 1: Risikolevel bestimmen
    risk_level = _determine_risk_level(assessment)
    
    # Schritt 2: Prüfe DSFA-Erfordernis
    requires_dsfa = _requires_dsfa(assessment, risk_level)
    
    # Schritt 3: Konkrete Findings generieren
    findings = _get_findings(assessment, risk_level)
    
    return DSGVOResult(
        risk_level=risk_level,
        requires_dsfa=requires_dsfa,
        findings=findings,
    )


# ============================================================================
# PRIVATE FUNKTIONEN zur Risikobestimmung
# ============================================================================

def _determine_risk_level(assessment: AssessmentState) -> str:
    """
    Bestimmt das aggregierte DSGVO-Risikolevel.
    
    Risikoniveau:
    - HOCH: Hochrisiko-Kombinationen (z. B. sensible Daten + auto. Entscheidung)
    - MITTEL: Moderate Risiken (z. B. viele Personendaten ohne Hochrisiko-Merkmal)
    - NIEDRIG: Minimale oder keine personenbezogenen Daten
    
    Returns:
        "Hoch" | "Mittel" | "Niedrig"
    """
    
    # Kurze Variablennamen für bessere Lesbarkeit
    has_personal = assessment.dsgvo_personenbezogen
    has_sensitive = assessment.dsgvo_sensitive
    has_auto_decision = assessment.dsgvo_auto_entscheidung
    has_profiling = assessment.dsgvo_profiling
    has_third_country = assessment.dsgvo_drittland
    data_volume = assessment.dsgvo_datenmenge
    has_toms = assessment.dsgvo_toms == "ja"
    
    # === HOCHRISIKO-KOMBINATIONEN ===
    # Wenn KEINE Personendaten, dann niedriges Risiko
    if not has_personal:
        return "Niedrig"
    
    # Automatisierte Entscheidung + sensible Daten → HOCH
    if has_auto_decision and has_sensitive:
        return "Hoch"
    
    # Profiling + sensible Daten → HOCH
    if has_profiling and has_sensitive:
        return "Hoch"
    
    # Sensible Daten + große Datenmenge + kein TOM → HOCH
    if has_sensitive and data_volume == "gross" and not has_toms:
        return "Hoch"
    
    # Automatisierte Entscheidung + große Datenmenge → HOCH
    if has_auto_decision and data_volume == "gross":
        return "Hoch"
    
    # === MITTLERES RISIKO ===
    # Personendaten + Drittland → MITTEL (ohne weitere Hochrisiko-Merkmale)
    if has_third_country:
        return "Mittel"
    
    # Profiling + Personendaten → MITTEL
    if has_profiling:
        return "Mittel"
    
    # Automatisierte Entscheidung (auch ohne sensible Daten) → MITTEL
    if has_auto_decision:
        return "Mittel"
    
    # Sensible Daten (auch ohne auto. Entscheidung) → MITTEL
    if has_sensitive:
        return "Mittel"
    
    # Große Datenmenge + Personendaten → MITTEL
    if data_volume == "gross":
        return "Mittel"
    
    # === NIEDRIGES RISIKO ===
    # Personendaten, aber keine der hochrisiko-Merkmale
    return "Niedrig"


def _requires_dsfa(assessment: AssessmentState, risk_level: str) -> bool:
    """
    Prüft, ob eine DSFA (Datenschutz-Folgenabschätzung nach Art. 35 DSGVO) 
    wahrscheinlich erforderlich ist.
    
    DSFA ist ERFORDERLICH bei:
    - Hochrisiko-Systeme (Art. 35 Abs. 3)
    - Automatisierte Entscheidungsfindung (Art. 35 Abs. 3 lit. a)
    - Groß angelegte Verarbeitung sensibler Daten (Art. 35 Abs. 3 lit. b)
    - Groß angelegte systematische Überwachung
    
    Returns:
        True, wenn eine DSFA wahrscheinlich erforderlich ist
    """    
    has_personal = assessment.dsgvo_personenbezogen
    has_sensitive = assessment.dsgvo_sensitive
    has_auto_decision = assessment.dsgvo_auto_entscheidung
    data_volume = assessment.dsgvo_datenmenge
    
    # DSFA wird definitiv nicht gebraucht ohne Personendaten
    if not has_personal:
        return False
    
    # HOCHRISIKO → immer DSFA
    if risk_level == "Hoch":
        return True
    
    # Automatisierte Entscheidung + Personendaten → DSFA meist erforderlich
    if has_auto_decision and has_personal:
        return True
    
    # Große Datenmenge + sensible Daten → DSFA meist erforderlich
    if data_volume == "gross" and has_sensitive:
        return True
    
    # Mittleres Risiko → DSFA oft empfohlen (konservativ: nein, nur Empfehlung)
    if risk_level == "Mittel":
        return False
    
    return False


def _get_findings(assessment: AssessmentState, risk_level: str) -> list:
    """
    Generiert konkrete DSGVO-Erkenntnisse (Findings).
    
    Diese sind nachvollziehbare, faktische Begründungen für das Risikolevel.
    Keine rechtliche Interpretation, sondern strukturierte Indikatoren.
    
    Returns:
        Liste von Erkenntnissen
    """
    
    findings = []
    
    # === PERSONENBEZOGENE DATEN ===
    if assessment.dsgvo_personenbezogen:
        findings.append("System verarbeitet personenbezogene Daten")
    else:
        findings.append("System verarbeitet keine personenbezogenen Daten (niedriges Risiko)")
        return findings
    
    # === BESONDERE KATEGORIEN (ART. 9 DSGVO) ===
    if assessment.dsgvo_sensitive:
        findings.append("System verarbeitet besondere Kategorien (Art. 9 DSGVO): Ethnie, Gesundheit, Gewerkschaft, biometrisch, etc.")
    
    # === AUTOMATISIERTE ENTSCHEIDUNGSFINDUNG (ART. 22) ===
    if assessment.dsgvo_auto_entscheidung:
        findings.append("System trifft automatisierte Einzelfall-Entscheidungen mit Rechtswirkung")
        findings.append("[ART. 22 DSGVO] Betroffene haben Recht auf menschliche Überprüfung")
    
    # === PROFILING ===
    if assessment.dsgvo_profiling:
        findings.append("System erstellt Profile / segmentiert Personen")
    
    # === DATENMENGE ===
    if assessment.dsgvo_datenmenge == "gross":
        findings.append(f"Große Datenmenge: Es werden viele / sensible Datenmengen verarbeitet")
    elif assessment.dsgvo_datenmenge == "mittel":
        findings.append(f"Mittlere Datenmenge")
    else:
        findings.append(f"Geringe Datenmenge")
    
    # === DRITTLANDÜBERMITTLUNG ===
    if assessment.dsgvo_drittland:
        findings.append("Daten werden in Drittländer übermittelt (Kap. 5 DSGVO)")
        findings.append("[ERFORDERLICH] Angemessenheitsbeschluss oder geeignete Garantien erforderlich")
    
    # === TECHNISCHE UND ORGANISATORISCHE MASSNAHMEN ===
    if assessment.dsgvo_toms == "nein":
        findings.append("Technische/organisatorische Maßnahmen (TOMs) sind nicht implementiert oder unklar")
        findings.append("[WARNUNG] Erhöhtes Risiko durch fehlende Sicherung")
    else:
        findings.append("Technische und organisatorische Maßnahmen sind implementiert")
    
    # === RISIKO-SPEZIFISCHE ERKENNTNISSE ===
    if risk_level == "Hoch":
        findings.append("RISIKOLEVEL: HOCH - Datenschutz-Folgenabschätzung (DSFA) ERFORDERLICH")
    elif risk_level == "Mittel":
        findings.append("RISIKOLEVEL: MITTEL - DSFA wird empfohlen")
    else:
        findings.append("RISIKOLEVEL: NIEDRIG - Minimale DSGVO-Anforderungen")
    
    return findings
