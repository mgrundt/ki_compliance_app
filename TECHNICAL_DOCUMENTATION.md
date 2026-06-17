# KI Compliance Assessment - Technische Dokumentation

## 1. Projektübersicht

Diese Anwendung ist ein regelbasiertes Governance-Tool zur strukturierten Klassifizierung von KI-Systemen nach dem EU AI Act. Sie ist als Streamlit-App implementiert und soll insbesondere für die interne Nutzung der Stadt Osnabrück dienen.

Ziel ist es, eine produktfähige, erweiterbare Architektur anzubieten, die eine klare Trennung zwischen UI, Business-Logik und Hilfsfunktionen sicherstellt.

## 2. Projektstruktur

```
ki_compliance_app/
│
├── app.py
├── TECHNICAL_DOCUMENTATION.md
├── Transparenz_KI.md
├── assessments.db
├── assessments/
│   ├── 20260325_111909_Attlassian_Rovo_.json
│   ├── 20260616_104139_Logic_Pro_Apple.json
│   ├── 20260616_104729_Logic_Pro_Apple.json
│
├── logic/
│   ├── ai_act.py
│   ├── models.py
│
├── ui/
│   ├── dashboard.py
│   ├── wizard.py
│   ├── result.py
│
└── utils/
    ├── helpers.py
```

## 3. Architektur

Die Architektur folgt einer klaren Dreiteilung:

- `app.py`: Entrypoint und Routing der Streamlit-Anwendung.
- `ui/`: Präsentationsschicht, die Benutzeroberflächen und Interaktionslogik kapselt.
- `logic/`: Business-Logik zur Klassifizierung von KI-Systemen.
- `utils/`: Hilfsfunktionen für Session-Management, Persistenz und Reporting.

### 3.1 Prinzipien

- Keine Geschäftslogik innerhalb der UI-Komponenten.
- Keine globalen Variablen; Status wird ausschließlich über `st.session_state` verwaltet.
- Assessment-Daten werden über `dataclass`-Modelle definiert.
- Jede Funktion ist klein, testbar und gezielt benannt.

## 4. Komponenten

### 4.1 `app.py`

- Initialisiert die Streamlit-Session und die SQLite-Datenbank über `helpers.initialize_session_state()`.
- Konfiguriert das Seitenlayout über `st.set_page_config()`.
- Nutzt die Variable `st.session_state.page` für das Seitennavigationsrouting.
- Lädt und rendert eine der drei UI-Seiten: `dashboard`, `wizard` oder `result`.

### 4.2 `ui/dashboard.py`

- Zeigt die Startseite mit einer Übersicht aller gespeicherten Assessments.
- Bietet Navigationselemente für:
  - Neues Assessment starten
  - Letztes Assessment fortsetzen
  - Ergebnisse anzeigen
- Verwendet `helpers.load_all_assessments()`, um gespeicherte Datensätze aus SQLite zu laden.
- Unterstützt Aktionen für ausgewählte Assessments: anzeigen, bearbeiten, PDF-Export und löschen.

### 4.3 `ui/wizard.py`

- Implementiert einen 4-stufigen Wizard zur Datenerfassung:
  1. Basisdaten & Rolle
  2. Verbotene Systeme
  3. Hochrisiko-Kriterien
  4. Begrenztes Risiko & Transparenzpflichten
- Nutzt eine `AssessmentState`-Instanz im `st.session_state`.
- Speichert Zwischenwerte direkt in das Assessment-Objekt.
- Führt die Klassifikation mit `logic.ai_act.classify()` aus.
- Speichert das Ergebnis direkt nach Abschluss mit `utils.helpers.save_assessment()`.

### 4.4 `ui/result.py`

- Präsentiert die Ergebnisse des abgeschlossenen Assessments.
- Zeigt:
  - Klassifizierung nach EU AI Act
  - Begründung
  - Anforderungen
  - Handlungsempfehlungen
- Bietet Optionen zum Speichern und Herunterladen als PDF.
- Erlaubt Navigation zu neuem Assessment, Bearbeitung oder Startseite.

### 4.5 `logic/models.py`

- Definiert zentrale Datentypen mittels `dataclass`:
  - `AssessmentState`
  - `AIActResult`
  - `DSGVOResult`
  - `ComplianceAssessment`
- Enthält das Enum `RiskClass` für die EU AI Act Risikoklassen.
- Enthält `TransparencyRequirement` zur strukturierten Darstellung von Kennzeichnungspflichten.

### 4.6 `logic/ai_act.py`

- Enthält die deterministische Klassifizierungslogik nach EU AI Act und städtischer Checkliste.
- Kapselt das Ergebnis in `AIActResult`.
- Klassifikationslogik:
  - Verbotene Systeme (Art. 5)
  - Hochrisiko-Systeme (Art. 6, Anhang III, EU-Datenbank)
  - Transparenzpflichtige Systeme (Art. 50)
  - Fallback: geringes Risiko
- Generiert Begründungstexte, Anforderungen und transparente Kennzeichnungsvorgaben.

### 4.7 `utils/helpers.py`

- Initialisiert die SQLite-Datenbank (`assessments.db`).
- Verwaltet Session-State-Grundwerte.
- Bietet CRUD-Funktionen für Assessments:
  - `save_assessment()`
  - `load_all_assessments()`
  - `load_assessment()`
  - `delete_assessment()`
- Erzeugt PDF-Berichte mit `fpdf` und strukturiertem Protokoll der Wizard-Eingaben.

## 5. Datenmodell und State

### 5.1 `AssessmentState`

Speichert alle Benutzereingaben und geschäftsrelevanten Indikatoren:

- Projektinformationen: `projektname`, `fachbereich`, `zweck`, `funktionsweise`, `nutzungsart`
- Rollenprüfung: `ai_role_betreiber`
- Verbotene Kriterien: `ai_subliminal_harmful`, `ai_exploits_vulnerability`, `ai_social_scoring`, `ai_biometric_identification`
- Hochrisiko-Kriterien: `ai_sicherheitskomponente`, `ai_konformitaetsbewertung`, `ai_eu_datenbank_gelistet`, `ai_area_*`
- Transparenzkriterien: `ai_nutzer_interaktion`, `ai_emotionserkennung_kategorisierung`, `ai_deepfake`, `ai_texte_oeffentliches_interesse`, `ai_menschliche_redaktionshoheit`
- GPAI-Indikatoren: `ai_gpai`, `ai_gpai_flops`

### 5.2 Session State

Wichtige `st.session_state` Schlüssel:

- `page`: Aktuelle Seite (`dashboard`, `wizard`, `result`)
- `wizard_step`: aktueller Wizard-Schritt
- `assessment`: Instanz von `AssessmentState`
- `ai_act_result`: Ergebnis der Klassifizierung
- `assessment_completed`: boolean für abgeschlossene Assessment-Workflows

## 6. Persistenz

### 6.1 SQLite-Datenbank

- Datenbankdatei: `assessments.db`
- Tabelle: `assessments`
- Spalten:
  - `id`
  - `projektname`
  - `fachbereich`
  - `classification`
  - `timestamp`
  - `raw_data`

### 6.2 Speicherung

- `save_assessment()` speichert alle Bewertungsdaten als JSON in `raw_data`.
- Es wird geprüft, ob bereits ein Datensatz mit demselben Projektnamen existiert, dann wird aktualisiert.
- `load_all_assessments()` lädt die Übersichtsdaten für das Dashboard.
- `load_assessment()` lädt die Detaildaten und rekonstruiert `AssessmentState`.

## 7. PDF-Reporting

- `helpers.generate_pdf_report()` erstellt einen PDF-Bericht mit `fpdf`.
- Der Bericht enthält:
  - Einstufung und Risikoniveau
  - Begründung
  - Projektdetails
  - Maßnahmen
  - Transparenzpflichten
  - Antwortenprotokoll des Wizards
- Unterstützt Unicode-Bereinigung für die Standard-Helvetica-Schriftart.

## 8. Betriebsanleitung

### 8.1 Voraussetzungen

- Python 3.10+ empfehlenswert
- Installierte Pakete:
  - `streamlit`
  - `fpdf`

### 8.2 Starten der App

```bash
cd "c:\Users\grundt\OneDrive - Stadt Osnabrück\Pers\Python\ki_compliance_app"
streamlit run app.py
```

### 8.3 Nutzung

1. Dashboard öffnen
2. Neues Assessment starten
3. Wizard-Schritte ausfüllen
4. Bewertung durchführen
5. Ergebnisse prüfen und ggf. PDF exportieren

## 9. Erweiterungspunkte

- `logic/dsgvo.py`: DSGVO-spezifische Risikoanalyse kann hier ergänzt werden.
- Validierung der Wizard-Eingaben könnte noch strikt typisiert und modulübergreifend zentralisiert werden.
- Automatisierte Tests für `logic.ai_act.classify()` und die Persistenzschicht fehlen derzeit.
- Internationalisierung/Mehrsprachigkeit wäre als weitere Ausbaustufe möglich.

## 10. Besonderheiten und Hinweise

- Die App dient der internen Risikobewertung, nicht als rechtliche Beratung.
- Die Klassifizierung ist regelbasiert und transparent dargestellt.
- Das Design orientiert sich an einer sachlichen Behördenoptik ohne verspielte Elemente.
- `Transparenz_KI.md` enthält ergänzende Hinweise für Transparenz- und Kennzeichnungspflichten.
- Die Änderungsdokumentation des Projekts befindet sich in `.copilot/changelog.md` und ist maßgeblich für den Entwicklungsverlauf.

## 11. Versionshistorie

- Alle relevanten Änderungen werden in `.copilot/changelog.md` dokumentiert.
- Das Changelog folgt dem Keep-a-Changelog-Format und ermöglicht nachvollziehbare Release-Historie.
- Vor größeren Anpassungen empfiehlt es sich, das Changelog zu prüfen, um bestehende Erweiterungen und Logikänderungen zu verstehen.

## 12. Dateiübersicht

- `app.py`: Main-Entrypoint und Routing
- `logic/models.py`: Dataclasses und Schemas
- `logic/ai_act.py`: EU AI Act Klassifizierungslogik
- `ui/dashboard.py`: Startseite und Overview
- `ui/wizard.py`: Wizard-Interview für Assessment-Daten
- `ui/result.py`: Ergebnisdarstellung
- `utils/helpers.py`: Session-Management, DB und PDF-Export
- `assessments.db`: Persistente SQLite-Datenbank
- `assessments/`: historische JSON-Exports
- `Transparenz_KI.md`: zusätzliche Transparenzdokumentation
- `.github/copilot-instructions.md`: interne Entwickleranweisungen
