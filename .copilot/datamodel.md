# Datenmodell & State-Definitionen

Copilot muss sich bei der Generierung von Feldern, Datenbankabfragen und UI-Inputs zwingend an diese Strukturen aus `logic/models.py` halten.

## 1. Datenklasse: `AssessmentState`
Hält alle Eingaben des Wizards. Jedes UI-Feld in `ui/wizard.py` muss exakt auf diese Attribute mappen:

* **Projektmetadaten:** `projektname` (str), `fachbereich` (str), `zweck` (str), `funktionsweise` (str), `nutzungsart` (str)
* **Rollen:** `ai_role_betreiber` (bool)
* **Verbote (Art. 5):** `ai_subliminal_harmful` (bool), `ai_exploits_vulnerability` (bool), `ai_social_scoring` (bool), `ai_biometric_identification` (bool)
* **Hochrisiko (Art. 6 / Anhang III):** `ai_sicherheitskomponente` (bool), `ai_konformitaetsbewertung` (bool), `ai_eu_datenbank_gelistet` (bool), sowie bereichsspezifische Flags wie `ai_area_critical_infrastructure` (bool) etc.
* **Transparenz (Art. 50):** `ai_nutzer_interaktion` (bool), `ai_emotionserkennung_kategorisierung` (bool), `ai_deepfake` (bool), `ai_texte_oeffentliches_interesse` (bool), `ai_menschliche_redaktionshoheit` (bool)
* **GPAI:** `ai_gpai` (bool), `ai_gpai_flops` (float/int)

## 2. Ergebnistypen
* `RiskClass` (Enum): `UNANNEHMBAR`, `HOCHRISIKO`, `BEGRENZT`, `GERING`
* `AIActResult` (Dataclass): Kapselt `risk_class` (RiskClass), `reasons` (list[str]), `requirements` (list[str]).

## 3. SQLite-Schema (`assessments.db`)
Tabelle `assessments`:
* `id`: INTEGER PRIMARY KEY AUTOINCREMENT
* `projektname`: TEXT (Unique, dient zur Identifikation bei Updates)
* `fachbereich`: TEXT
* `classification`: TEXT (String-Repräsentation des Risiko-Enums)
* `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP
* `raw_data`: TEXT (Vollständige Serialisierung des `AssessmentState` als JSON)