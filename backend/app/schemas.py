from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class RiskClass(str, Enum):
    GERING = "Geringes Risiko"
    BEGRENZT = "Begrenztes Risiko"
    HOCHRISIKO = "Hochrisiko"
    VERBOTEN = "Verboten"


class TransparencyRequirement(BaseModel):
    category: str
    requirement: str
    placement: str = ""
    wording_suggestion: str = ""
    mandatory: bool = True


class AssessmentInput(BaseModel):
    """Wizard-/Assessment-Eingaben (Pydantic v2)."""

    model_config = ConfigDict(extra="ignore")

    projektname: str = ""
    fachbereich: str = ""
    zweck: str = ""
    funktionsweise: str = ""
    nutzungsart: str = ""

    ai_role_betreiber: bool = False

    ai_subliminal_harmful: bool = False
    ai_exploits_vulnerability: bool = False
    ai_social_scoring: bool = False
    ai_biometric_identification: bool = False

    ai_is_machine_based: bool = True
    ai_is_inferencing: bool = True
    ai_exemption_research_or_military: bool = False
    ai_is_narrow_auxiliary_task: bool = False

    ai_sicherheitskomponente: bool = False
    ai_konformitaetsbewertung: bool = False
    ai_eu_datenbank_gelistet: bool = False

    ai_area_biometry: bool = False
    ai_area_critical: bool = False
    ai_area_education: bool = False
    ai_area_employment: bool = False
    ai_area_public_services: bool = False
    ai_area_law_enforcement: bool = False
    ai_area_migration: bool = False
    ai_area_justice: bool = False

    ai_kritische_infra: bool = False
    ai_personal: bool = False
    ai_rechtswirkung: bool = False
    ai_biometrie: bool = False

    ai_nutzer_interaktion: bool = False
    ai_emotionserkennung_kategorisierung: bool = False
    ai_deepfake: bool = False
    ai_gpai: bool = False
    ai_gpai_flops: float = 0.0

    ai_texte_oeffentliches_interesse: bool = False
    ai_menschliche_redaktionshoheit: bool = False

    abschliessende_beurteilung: str = ""
    abschliessende_massnahmen: str = ""

    @model_validator(mode="before")
    @classmethod
    def migrate_legacy_fields(cls, data: Any) -> Any:
        if isinstance(data, dict) and "ai_nutzer_interaktion" not in data and "ai_buerger_interaktion" in data:
            data = dict(data)
            data["ai_nutzer_interaktion"] = data["ai_buerger_interaktion"]
        return data


class AIActResult(BaseModel):
    classification: str
    reasoning: str
    risk_class: RiskClass = RiskClass.GERING
    requirements: list[str] = Field(default_factory=list)
    transparency_requirements: list[TransparencyRequirement] = Field(default_factory=list)


class ClassifyRequest(BaseModel):
    assessment: AssessmentInput


class ClassifyResponse(BaseModel):
    result: AIActResult


class SaveAssessmentRequest(BaseModel):
    assessment: AssessmentInput
    ai_act_result: AIActResult

    @field_validator("assessment")
    @classmethod
    def require_final_assessment(cls, v: AssessmentInput) -> AssessmentInput:
        if not (v.abschliessende_beurteilung or "").strip():
            raise ValueError("Begründung der abschließenden Beurteilung ist Pflicht.")
        if not (v.abschliessende_massnahmen or "").strip():
            raise ValueError("Geplante bzw. erforderliche Maßnahmen sind Pflicht.")
        if not (v.projektname or "").strip():
            raise ValueError("Projektname ist Pflicht.")
        return v


class AssessmentSummary(BaseModel):
    id: int
    projektname: str
    fachbereich: str | None = None
    classification: str | None = None
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class AssessmentDetail(BaseModel):
    id: int
    projektname: str
    fachbereich: str | None = None
    classification: str | None = None
    timestamp: datetime
    assessment: AssessmentInput
    ai_act_result: AIActResult
    raw_data: dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)


class SaveAssessmentResponse(BaseModel):
    id: int
    message: str = "Assessment gespeichert."
