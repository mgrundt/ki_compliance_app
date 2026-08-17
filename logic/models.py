"""
Datenmodelle für KI-Compliance-Assessment.

Diese Module definieren die Struktur aller Eingaben und Ergebnisse.
"""

import dataclasses
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List


class RiskClass(str, Enum):
    """
    Risikoklasse nach EU AI Act (Osnabrück-Implementierung).
    """
    GERING = "Geringes Risiko"
    BEGRENZT = "Begrenztes Risiko"
    HOCHRISIKO = "Hochrisiko"
    VERBOTEN = "Verboten"


@dataclass
class TransparencyRequirement:
    """
    Transparenzpflicht für ein KI-System.
    """
    category: str
    requirement: str
    placement: str = ""          # Neu aus Leitfaden (z.B. "Fusszeile, Impressum")
    wording_suggestion: str = "" # Neu aus Leitfaden (Konkrete Formulierungshilfe)
    mandatory: bool = True


@dataclass
class AssessmentState:
    """
    Erfasst alle Benutzereingaben im Wizard.
    Basis für die Compliance-Analyse in ai_act.py.
    """
    
    # === BASISDATEN ===
    projektname: str = ""
    fachbereich: str = ""
    zweck: str = ""
    funktionsweise: str = ""
    nutzungsart: str = ""
    
    # === ROLLENPRÜFUNG (OSNABRÜCK-SPEZIFISCH) ===
    ai_role_betreiber: bool = False
    """Soll das KI-System in der Rolle als Betreiber genutzt werden? (Einzig zulässige Rolle)"""

    # === VERBOTENE SYSTEME (ART. 5) ===
    ai_subliminal_harmful: bool = False
    ai_exploits_vulnerability: bool = False
    ai_social_scoring: bool = False
    ai_biometric_identification: bool = False

    # === SCOPE-GATEKEEPER (ART. 3 / ART. 2) ===
    ai_is_machine_based: bool = True
    """Ist das System maschinengestützt und operiert mit einer gewissen Autonomie?"""

    ai_is_inferencing: bool = True
    """Leitet das System aus Eingabedaten Modelle ab, um Vorhersagen, Inhalte oder Entscheidungen zu generieren?"""

    ai_exemption_research_or_military: bool = False
    """Wird das System ausschließlich für nationale Sicherheit/Militär oder reine wissenschaftliche Forschung vor Markteintritt genutzt?"""

    ai_is_narrow_auxiliary_task: bool = False
    """Erfüllt das System NUR vorbereitende oder eng begrenzte Hilfsaufgaben ohne eigene Entscheidungsrelevanz?"""

    # === HOCHRISIKOSYSTEME (ART. 6 & ANHANG III) ===
    # Neu aus Checkliste: Produkt-Sicherheitskomponenten (Art. 6 Abs. 1)
    ai_sicherheitskomponente: bool = False
    """Sicherheitskomponente für ein Produkt, das EU-Harmonisierungsvorschriften unterliegt, oder selbst ein solches Produkt"""
    
    ai_konformitaetsbewertung: bool = False
    """Muss das KI-System einer externen Konformitätsbewertung unterzogen werden?"""
    
    # Neu aus Checkliste: EU-Datenbank-Prüfung
    ai_eu_datenbank_gelistet: bool = False
    """Ist das KI-System bereits in der EU-Datenbank für Hochrisiko-KI-Systeme gelistet?"""

    # Anhang III Bereiche
    ai_area_biometry: bool = False
    ai_area_critical: bool = False
    ai_area_education: bool = False
    ai_area_employment: bool = False
    ai_area_public_services: bool = False
    ai_area_law_enforcement: bool = False
    ai_area_migration: bool = False
    ai_area_justice: bool = False
    
    # Bestandsvariablen (für Kompatibilität mit dem Rest der App)
    ai_kritische_infra: bool = False
    ai_personal: bool = False
    ai_rechtswirkung: bool = False
    ai_biometrie: bool = False

    # === BEGRENZTES RISIKO / TRANSPARENZ (ART. 50) ===
    ai_nutzer_interaktion: bool = False
    """Korrektur: Ist das System für die Interaktion mit natürlichen Personen bestimmt? (Ehemals ai_buerger_interaktion)"""
    
    # Neu aus Checkliste: Emotionserkennung / Kategorisierung getrennt von Identifizierung
    ai_emotionserkennung_kategorisierung: bool = False
    """Ist das System zur Emotionserkennung oder biometrischen Kategorisierung bestimmt?"""
    
    # Neu aus Checkliste: Deepfakes
    ai_deepfake: bool = False
    """Erzeugt oder manipuliert das System Bild-, Ton- oder Videoinhalte (Deepfakes)?"""

    # === GPAI ===
    ai_gpai: bool = False
    ai_gpai_flops: float = 0.0

    # === NEU AUS TRANSPARENZ_KI.MD ===
    ai_texte_oeffentliches_interesse: bool = False
    """Werden mit dem System Texte erzeugt, um die Öffentlichkeit über Angelegenheiten von öffentlichem Interesse zu informieren?"""
    
    ai_menschliche_redaktionshoheit: bool = False
    """Werden die generierten Texte umfassend von einem Menschen überarbeitet, redaktionell kontrolliert und die redaktionelle Verantwortung übernommen?"""

    # === ABSCHLIESSENDE BEURTEILUNG (MANUELL, ERGEBNISSEITE) ===
    abschliessende_beurteilung: str = ""
    """Fachliche Gesamtbeurteilung mit Begründung auf Basis der automatischen Klassifizierung."""

    abschliessende_massnahmen: str = ""
    """Konkret geplante oder erforderliche Maßnahmen aus Sicht des Fachbereichs."""

    @classmethod
    def from_dict(cls, data: dict) -> "AssessmentState":
        """Erstellt einen AssessmentState aus gespeicherten JSON-Daten."""
        data = dict(data)
        if "ai_nutzer_interaktion" not in data and "ai_buerger_interaktion" in data:
            data["ai_nutzer_interaktion"] = data["ai_buerger_interaktion"]
        defaults = cls()
        kwargs = {
            field.name: data.get(field.name, getattr(defaults, field.name))
            for field in dataclasses.fields(cls)
        }
        return cls(**kwargs)

@dataclass
class AIActResult:
    """
    Klassifizierungsergebnis nach EU AI Act.
    """
    classification: str
    reasoning: str
    risk_class: RiskClass = RiskClass.GERING
    requirements: List[str] = field(default_factory=list)
    transparency_requirements: List[TransparencyRequirement] = field(default_factory=list)


# === DSGVO ERGÄNZUNG ===
# Wird von helpers.py beim Laden/Exportieren historischer Daten verlangt
@dataclass
class DSGVOResult:
    """
    Struktur für das DSGVO-Ergebnis.
    """
    risk_level: str = "Niedrig"
    requires_dsfa: bool = False
    findings: List[str] = field(default_factory=list)


@dataclass
class ComplianceAssessment:
    """
    Komplettes Bewertungsergebnis.
    """
    assessment_state: AssessmentState
    ai_act_result: AIActResult
    dsgvo_result: DSGVOResult = field(default_factory=lambda: DSGVOResult())
    timestamp: datetime = field(default_factory=datetime.now)
    
    def summary(self) -> str:
        return f"{self.assessment_state.projektname} → {self.ai_act_result.classification}"