export type TransparencyRequirement = {
  category: string;
  requirement: string;
  placement?: string;
  wording_suggestion?: string;
  mandatory?: boolean;
};

export type AssessmentInput = {
  projektname: string;
  fachbereich: string;
  zweck: string;
  funktionsweise: string;
  nutzungsart: string;
  ai_role_betreiber: boolean;
  ai_subliminal_harmful: boolean;
  ai_exploits_vulnerability: boolean;
  ai_social_scoring: boolean;
  ai_biometric_identification: boolean;
  ai_is_machine_based: boolean;
  ai_is_inferencing: boolean;
  ai_exemption_research_or_military: boolean;
  ai_is_narrow_auxiliary_task: boolean;
  ai_sicherheitskomponente: boolean;
  ai_konformitaetsbewertung: boolean;
  ai_eu_datenbank_gelistet: boolean;
  ai_area_biometry: boolean;
  ai_area_critical: boolean;
  ai_area_education: boolean;
  ai_area_employment: boolean;
  ai_area_public_services: boolean;
  ai_area_law_enforcement: boolean;
  ai_area_migration: boolean;
  ai_area_justice: boolean;
  ai_kritische_infra: boolean;
  ai_personal: boolean;
  ai_rechtswirkung: boolean;
  ai_biometrie: boolean;
  ai_nutzer_interaktion: boolean;
  ai_emotionserkennung_kategorisierung: boolean;
  ai_deepfake: boolean;
  ai_gpai: boolean;
  ai_gpai_flops: number;
  ai_texte_oeffentliches_interesse: boolean;
  ai_menschliche_redaktionshoheit: boolean;
  abschliessende_beurteilung: string;
  abschliessende_massnahmen: string;
};

export type AIActResult = {
  classification: string;
  reasoning: string;
  risk_class: string;
  requirements: string[];
  transparency_requirements: TransparencyRequirement[];
};

export type AssessmentSummary = {
  id: number;
  projektname: string;
  fachbereich: string | null;
  classification: string | null;
  timestamp: string;
};

export const emptyAssessment = (): AssessmentInput => ({
  projektname: "",
  fachbereich: "",
  zweck: "",
  funktionsweise: "",
  nutzungsart: "",
  ai_role_betreiber: false,
  ai_subliminal_harmful: false,
  ai_exploits_vulnerability: false,
  ai_social_scoring: false,
  ai_biometric_identification: false,
  ai_is_machine_based: true,
  ai_is_inferencing: true,
  ai_exemption_research_or_military: false,
  ai_is_narrow_auxiliary_task: false,
  ai_sicherheitskomponente: false,
  ai_konformitaetsbewertung: false,
  ai_eu_datenbank_gelistet: false,
  ai_area_biometry: false,
  ai_area_critical: false,
  ai_area_education: false,
  ai_area_employment: false,
  ai_area_public_services: false,
  ai_area_law_enforcement: false,
  ai_area_migration: false,
  ai_area_justice: false,
  ai_kritische_infra: false,
  ai_personal: false,
  ai_rechtswirkung: false,
  ai_biometrie: false,
  ai_nutzer_interaktion: false,
  ai_emotionserkennung_kategorisierung: false,
  ai_deepfake: false,
  ai_gpai: false,
  ai_gpai_flops: 0,
  ai_texte_oeffentliches_interesse: false,
  ai_menschliche_redaktionshoheit: false,
  abschliessende_beurteilung: "",
  abschliessende_massnahmen: "",
});

export const WIZARD_STEPS = [
  {
    title: "Scope – Ist es KI?",
    intro:
      "Bevor wir Ihr System einstufen, klären wir: Fällt es überhaupt unter die EU-KI-Regeln? Nicht jede automatisierte Software ist automatisch „KI“.",
  },
  {
    title: "Basisdaten & Rolle",
    intro:
      "Beschreiben Sie das System und bestätigen Sie die Betreiberrolle – die vorgesehene Rolle bei der Stadt Osnabrück.",
  },
  {
    title: "Verbotene Anwendungen",
    intro:
      "Prüfen Sie, ob das System zu grundsätzlich unzulässigen Praktiken nach Art. 5 gehört.",
  },
  {
    title: "Hochrisiko / Anhang III",
    intro:
      "Prüfen Sie sensible Einsatzbereiche und Produktpfade. Hochrisiko-Systeme sind bei der Stadt in der Regel nicht vorgesehen.",
  },
  {
    title: "Transparenz & GPAI",
    intro:
      "Transparenz- und Kennzeichnungspflichten nach Art. 50 sowie Hinweise zu GPAI. Verbindlich seit 02.08.2026.",
  },
] as const;
