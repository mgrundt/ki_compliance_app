"""
Datenmodelle für KI-Compliance-Assessment.

Diese Module definieren die Struktur aller Eingaben und Ergebnisse.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List


class RiskClass(str, Enum):
    """
    Risikoklasse nach EU AI Act (Osnabrück-Implementierung).
    
    Hierarchie in aufsteigender Strenge:
    - GERING: Keine spezifischen Anforderungen
    - BEGRENZT: Transparenzpflichten
    - HOCHRISIKO: Umfangreiche Compliance-Anforderungen
    - VERBOTEN: System ist nicht zulässig
    """
    GERING = "Geringes Risiko"
    BEGRENZT = "Begrenztes Risiko"
    HOCHRISIKO = "Hochrisiko"
    VERBOTEN = "Verboten"


@dataclass
class TransparencyRequirement:
    """
    Transparenzpflicht für ein KI-System.
    
    Zentrale Verantwortung: Der Fachbereich muss diese umsetzen.
    """
    category: str
    """Z.B. 'Interaktion mit Personen', 'Biometrische Kategorisierung', 'Deepfakes'"""
    requirement: str
    """Konkrete Handlung, die umzusetzen ist"""
    mandatory: bool = True
    """Ob die Anforderung verbindlich ist"""



@dataclass
class AssessmentState:
    """
    Erfasst alle Benutzereingaben im Wizard.
    
    Wird in st.session_state.assessment gespeichert und dient als
    Basis für die Compliance-Analyse in ai_act.py und dsgvo.py.
    """
    
    # === BASISDATEN ===
    projektname: str = ""
    """Name des zu bewertenden KI-Systems"""
    
    fachbereich: str = ""
    """Verantwortlicher Fachbereich/Abteilung"""
    
    zweck: str = ""
    """Wofür wird die KI verwendet? (Geschäftszweck)"""
    
    funktionsweise: str = ""
    """Wie funktioniert die KI technisch?"""
    
    nutzungsart: str = ""
    """Wie wird die KI eingesetzt? (z. B. zur Entscheidungsfindung, Analyse, etc.)"""
    
    # === EU AI ACT - RELEVANZPRÜFUNG ===
    ai_kritische_infra: bool = False
    """Ist das System eine kritische Infrastruktur oder steuert sie?"""
    
    ai_personal: bool = False
    """Hat das System Zugriff auf personenbezogene Daten?"""
    
    ai_rechtswirkung: bool = False
    """Erzeugt das System Entscheidungen mit echter Rechtswirkung?"""
    
    ai_biometrie: bool = False
    """Nutzt das System Biometrische Daten? (Gesicht, Fingerabdruck, etc.)"""
    
    ai_buerger_interaktion: bool = False
    """Interagiert das System direkt mit Bürgern/Bürgerinnen?"""
    
    # === OSNABRÜCK SPEZIFISCHE ERWEITERUNGEN ===
    ai_role_betreiber: bool = False
    """Wird das System in der Rolle des Betreibers genutzt? (andersfalls unzulässig)"""
    
    # Verbotene Praktiken
    ai_subliminal_harmful: bool = False
    """Nutzen des Systems zur schadhaften Beeinflussung (unterschwellig)"""
    ai_exploits_vulnerability: bool = False
    """Nutzt das System Alter/Behinderung zur Ausbeutung?"""
    ai_social_scoring: bool = False
    """Bewertet das System Vertrauenswürdigkeit aufgrund von Verhalten/Vorhersagen?"""
    ai_biometric_identification: bool = False
    """Verwendet das System biometrische Daten zur Identifizierung?"""
    
    # Hochrisiko-Bereiche (mehrfach auswählbar)
    ai_area_biometry: bool = False
    """Einsatz in biometrischen Bereichen (z. B. Gesichtserkennung)"""
    ai_area_critical: bool = False
    """Einsatz in kritischer Infrastruktur (Wasser, Strom, Gas, Verwaltung)"""
    ai_area_education: bool = False
    """Einsatz im Bildungsbereich"""
    ai_area_employment: bool = False
    """Einsatz in Beschäftigung/HR"""
    ai_area_public_services: bool = False
    """Einsatz in öffentlichen Diensten (Notrufe, Kreditwürdigkeit)"""
    ai_area_law_enforcement: bool = False
    """Einsatz in Strafverfolgung/Justiz"""
    ai_area_migration: bool = False
    """Einsatz in Migration/Asyl/Grenzmanagement"""
    ai_area_justice: bool = False
    """Einsatz im Bereich Rechtspflege"""
    
    # GPAI-Merkmale (optional)
    ai_gpai: bool = False
    """Ist das System ein General Purpose AI-Modell?"""
    ai_gpai_flops: float = 0.0
    """Trainingskapazität in FLOPS (nur relevant bei GPAI)"""
    
    # === DSGVO - DATENSCHUTZFRAGEN ===
    dsgvo_personenbezogen: bool = False
    """Verarbeitet das System Personenbezogene Daten?"""
    
    dsgvo_sensitive: bool = False
    """Verarbeitet das System besondere Kategorien? (Ethnie, Gesundheit, etc.)"""
    
    dsgvo_profiling: bool = False
    """Erstellt das System Profile oder Segmentierungen?"""
    
    dsgvo_auto_entscheidung: bool = False
    """Trifft das System automatisierte Einzelfallentscheidungen?"""
    
    dsgvo_drittland: bool = False
    """Werden Daten außerhalb der EU verarbeitet?"""
    
    dsgvo_datenmenge: str = "gering"
    """Umfang: 'gering' | 'mittel' | 'gross'"""
    
    dsgvo_toms: str = "ja"
    """Sind Technische und Organisatorische Maßnahmen implementiert? 'ja' | 'nein'"""


@dataclass
class AIActResult:
    """
    Klassifizierungsergebnis nach EU AI Act.
    
    Wird von ai_act.py erzeugt und enthält:
    - Klassifizierung (Verboten/Hochrisiko/Transparent/Minimal)
    - Begründung
    - Konkrete Anforderungen und Transparenzpflichten
    """
    
    classification: str
    """'Verboten' | 'Hochrisiko' | 'Transparenzpflicht' | 'Minimales Risiko'"""
    
    reasoning: str
    """Kurze, verständliche Begründung für die Klassifizierung"""
    
    risk_class: RiskClass = RiskClass.GERING
    """Objekt-basierte Risikoklassifizierung (VERBOTEN, HOCHRISIKO, BEGRENZT, GERING)"""
    
    requirements: List[str] = field(default_factory=list)
    """Konkrete Anforderungen/Maßnahmen aus dem EU AI Act"""
    
    transparency_requirements: List[TransparencyRequirement] = field(default_factory=list)
    """Liste der Transparenzpflichten für den Fachbereich"""


@dataclass
class DSGVOResult:
    """
    DSGVO-Risikoanalyse-Ergebnis.
    
    Wird von dsgvo.py erzeugt und bewertet das Datenschutzrisiko strukturiert.
    KEINE rechtliche Auskunft, nur technische Indikatoren.
    """
    
    risk_level: str
    """'Hoch' | 'Mittel' | 'Niedrig' - aggregiertes Risikoniveau"""
    
    requires_dsfa: bool
    """Ist eine DSFA (Datenschutz-Folgenabschätzung) wahrscheinlich erforderlich?"""
    
    findings: List[str] = field(default_factory=list)
    """Konkrete Erkenntnisse/Risikoindikationen, die identifiziert wurden"""


@dataclass
class ComplianceAssessment:
    """
    Komplettes Bewertungsergebnis.
    
    Kombiniert:
    - Eingaben (AssessmentState)
    - AI-Act-Klassifizierung (AIActResult)
    - DSGVO-Risiko (DSGVOResult)
    - Metadaten (Zeitstempel)
    
    Dies ist das Hauptergebnis und wird zum Anzeigen/Exportieren verwendet.
    """
    
    assessment_state: AssessmentState
    """Die Benutzereingaben"""
    
    ai_act_result: AIActResult
    """Klassifizierung nach EU AI Act"""
    
    dsgvo_result: DSGVOResult
    """DSGVO-Risikoanalyse"""
    
    timestamp: datetime = field(default_factory=datetime.now)
    """Wann wurde diese Bewertung durchgeführt?"""
    
    def summary(self) -> str:
        """Gibt eine kurze Ein-Zeilen-Zusammenfassung zurück."""
        return (
            f"{self.assessment_state.projektname} → "
            f"AI Act: {self.ai_act_result.classification}, "
            f"DSGVO Risk: {self.dsgvo_result.risk_level}"
        )