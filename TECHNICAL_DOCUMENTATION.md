# KI Compliance Assessment - Technische Dokumentation

**Stand:** 17.08.2026  
**Status:** Alpha (produktive Nutzung intern, keine Rechtsberatung)

## 1. Projektübersicht

Diese Anwendung ist ein regelbasiertes Governance-Tool zur strukturierten Klassifizierung von KI-Systemen nach dem EU AI Act (Verordnung (EU) 2024/1689). Sie ist als Streamlit-App implementiert und richtet sich an die interne Nutzung der Stadt Osnabrück.

Ziel ist eine produktfähige, erweiterbare Architektur mit klarer Trennung zwischen UI, Business-Logik und Hilfsfunktionen.

### 1.1 Kernfunktionen

- Wizard-basierte Erfassung und Einstufung nach städtischer Checkliste (Softwarefreigabeverfahren KI-Teil)
- Deterministische Klassifizierung: Verboten / Hochrisiko / Transparenzpflicht / geringes Risiko
- Abschließende fachliche Beurteilung (Pflichtfelder) vor Speichern und PDF-Export
- Persistenz in SQLite
- PDF-Bericht mit Antwortenprotokoll, abschließender Beurteilung und klickbaren Rechtsquellen
- Dunkelblaue Corporate-Farben (UI-Theme und PDF, `#003366`)
- Verlinkung zum offiziellen [EU KI-VO Explorer](https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer)

## 2. Projektstruktur

```
ki_compliance_app/
│
├── app.py
├── requirements.txt
├── README.md
├── TECHNICAL_DOCUMENTATION.md
├── assessments.db          # lokal, wird zur Laufzeit angelegt
│
├── .streamlit/
│   └── config.toml         # Theme (primaryColor #003366)
│
├── logic/
│   ├── ai_act.py           # Klassifizierungslogik
│   └── models.py           # Dataclasses & Enums
│
├── ui/
│   ├── dashboard.py
│   ├── wizard.py           # 5-stufiger Wizard
│   └── result.py
│
└── utils/
    ├── helpers.py          # Session, SQLite, PDF
    └── legal_sources.py    # Links zum AI Act Explorer
```

## 3. Architektur

- `app.py`: Entrypoint, Routing, globale Sidebar mit Rechtsquellen
- `ui/`: Präsentationsschicht
- `logic/`: Geschäftslogik (keine UI-Abhängigkeiten)
- `utils/`: Persistenz, PDF, Rechtsquellen-Links

### 3.1 Prinzipien

- Keine Geschäftslogik in UI-Komponenten
- Status ausschließlich über `st.session_state`
- Assessment-Daten als `dataclass`
- Speichern mutiert Session-Objekte nicht (Deep-Copy vor JSON-Serialisierung)

## 4. Komponenten

### 4.1 `app.py`

- Initialisiert Session und DB über `helpers.initialize_session_state()`
- Rendert Sidebar mit Rechtsquellen (`legal_sources.render_sidebar()`)
- Routed nach `st.session_state.page`: `dashboard` | `wizard` | `result`

### 4.2 `ui/dashboard.py`

- Startseite mit Übersicht gespeicherter Assessments
- Aktionen: anzeigen, bearbeiten, PDF-Export, löschen
- Link zum EU AI Act Explorer im Einleitungstext

### 4.3 `ui/wizard.py`

5-stufiger Wizard. Unter jeder Überschrift ein blaues Infokästchen (`st.info`) in verständlicher Sprache.

| Schritt | Inhalt |
|--------|--------|
| 1 | Scope: Ist es KI? (maschinengestützt, Inferencing, Ausnahmen) |
| 2 | Basisdaten & Betreiberrolle |
| 3 | Verbotene Anwendungen (Art. 5) |
| 4 | Hochrisiko: Produktpfad, Anhang III a–h, EU-Datenbank (Art. 6 / 71) |
| 5 | Transparenz / Kennzeichnung (Art. 50), Texte öff. Interesse, GPAI |

Je Schritt: Caption mit Rechtsquellen-Links (`legal_sources.render_wizard_step_sources`).

Je Schritt: Caption mit Rechtsquellen-Links (`legal_sources.render_wizard_step_sources`).

Nach Abschluss: `classify()` → Navigation zur Ergebnisseite (kein automatisches Speichern mehr).

### 4.4 `ui/result.py`

- Klassifizierung in dunkelblauen Bannern (statt Rot/Orange)
- Begründung, Anforderungen, Handlungsempfehlungen
- **Abschließende Beurteilung** (Pflicht): Begründung + geplante Maßnahmen
- Speichern & PDF erst nach vollständiger Beurteilung (Buttons deaktiviert + serverseitige Validierung)
- Rechtsquellen zur jeweiligen Einstufung

### 4.5 `logic/models.py`

- `AssessmentState`, `AIActResult`, `DSGVOResult`, `ComplianceAssessment`
- `AssessmentState.from_dict()` zum Laden aus SQLite-JSON
- Pflichtfelder Ergebnisseite: `abschliessende_beurteilung`, `abschliessende_massnahmen`
- `RiskClass`: Geringes Risiko | Begrenztes Risiko | Hochrisiko | Verboten
- `TransparencyRequirement`: category, requirement, placement, wording_suggestion

### 4.6 `logic/ai_act.py`

Deterministische Klassifizierung gemäß Checkliste Stadt Osnabrück:

1. **Scope:** Kein KI-System / vom Anwendungsbereich befreit → früher Return  
2. **Verboten (Art. 5):** eine der vier Verbot-Fragen = Ja  
3. **Hochrisiko:**  
   - Produktpfad: Sicherheitskomponente **UND** Konformitätsbewertung  
   - **ODER** Anhang III  
   - **ODER** EU-Datenbank-Eintrag  
   - Optional: mildere Einstufung bei eng begrenzter Hilfsaufgabe (Art. 6 Abs. 3), nur wenn Anhang III und keine EU-DB / kein Produktpfad  
4. **Transparenzpflicht (Art. 50):** Interaktion, Emotionserkennung/Kategorisierung, Deepfake, Texte öff. Interesse, oder GPAI  
   - Hinweis: Transparenzpflichten gelten seit **02.08.2026**  
5. **Fallback:** geringes / minimales Risiko  

GPAI mit Trainingskapazität ≥ 10^25 FLOPS: zusätzlicher Hinweis auf systemisches Risiko.

### 4.7 `utils/helpers.py`

- SQLite-CRUD für Assessments
- `get_final_assessment_status()` / `validate_final_assessment()`: Pflichtprüfung vor Speichern/PDF
- `save_assessment()`: Deep-Copy, damit Session-Enums/Objekte nicht überschrieben werden
- `generate_pdf_report()`:
  - Einstufung (Blautöne), Details, Maßnahmen, abschließende Beurteilung
  - Transparenzvorgaben, Protokoll der Wizard-Antworten inkl. GPAI
  - Abschnitt Rechtsquellen (klickbare Links)
  - Textbereinigung: Emojis entfernen, typografische Anführungszeichen normalisieren (`clean_pdf_text`)

### 4.8 `utils/legal_sources.py`

Zentrale Verlinkung zum AI Act Service Desk:

- Basis: `https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer`
- Artikel: `…/de/ai-act/article-{n}`
- Anhänge: `…/de/ai-act/annex-{n}` (z. B. Anhang III → `annex-3`)

Verwendung: Sidebar, Wizard-Captions, Ergebnisseite, PDF.

## 5. Datenmodell und Session State

### 5.1 Wichtige `AssessmentState`-Felder

- Basis: `projektname`, `fachbereich`, `zweck`, `funktionsweise`, `nutzungsart`
- Rolle: `ai_role_betreiber`
- Scope: `ai_is_machine_based`, `ai_is_inferencing`, `ai_exemption_research_or_military`
- Verboten: `ai_subliminal_harmful`, `ai_exploits_vulnerability`, `ai_social_scoring`, `ai_biometric_identification`
- Hochrisiko: `ai_sicherheitskomponente`, `ai_konformitaetsbewertung`, `ai_eu_datenbank_gelistet`, `ai_area_*`, `ai_is_narrow_auxiliary_task`
- Transparenz: `ai_nutzer_interaktion`, `ai_emotionserkennung_kategorisierung`, `ai_deepfake`, `ai_texte_oeffentliches_interesse`, `ai_menschliche_redaktionshoheit`
- GPAI: `ai_gpai`, `ai_gpai_flops`
- Abschließende Beurteilung: `abschliessende_beurteilung`, `abschliessende_massnahmen` (Pflicht vor Speichern/PDF)

### 5.2 Session State

- `page`, `wizard_step`, `assessment`, `ai_act_result`, `assessment_completed`

## 6. Persistenz

- Datei: `assessments.db` (lokal zur Laufzeit)
- Tabelle `assessments`: id, projektname, fachbereich, classification, timestamp, raw_data (JSON)
- Update bei gleichem Projektnamen, sonst Insert

## 7. PDF-Reporting

Inhalt:

1. Einstufung nach EU AI Act  
2. Projektdetails  
3. Maßnahmen / Handlungspflichten (automatisch)  
4. Abschließende Beurteilung (Fachbereich, Pflicht)  
5. Kennzeichnungsvorgaben (Art. 50), falls vorhanden  
6. Protokoll der Wizard-Eingaben (inkl. GPAI)  
7. Rechtsquellen (klickbare Explorer-Links)  

Abhängigkeit: **fpdf2** (nicht das veraltete Paket `fpdf`).

## 8. Betriebsanleitung

### 8.1 Voraussetzungen

- Python 3.10+
- Abhängigkeiten aus `requirements.txt`: `streamlit`, `pandas`, `fpdf2`

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 8.2 Start

```bash
cd "c:\Users\grundt\OneDrive - Stadt Osnabrück\Pers\Python\ki_compliance_app"
python -m streamlit run app.py --server.port 8502
```

Hinweis: Port 8501 kann durch andere Streamlit-Apps belegt sein; ggf. `--server.port 8502` nutzen. Falls `streamlit` nicht im PATH liegt: `python -m streamlit` verwenden.

### 8.3 Nutzung

1. Dashboard öffnen  
2. Neues Assessment starten  
3. Wizard-Schritte ausfüllen  
4. Bewertung durchführen (automatische Klassifizierung)  
5. Ergebnisse prüfen, **abschließende Beurteilung** ergänzen (Pflicht)  
6. Speichern und PDF exportieren  

## 9. Abgleich mit Checkliste (Softwarefreigabeverfahren KI-Teil)

| Checkliste | Umsetzung |
|------------|-----------|
| Betreiberrolle | Wizard Schritt 2 |
| Verbotene Systeme (4 Fragen) | Wizard Schritt 3 |
| Hochrisiko Q1∧Q2 / Anhang III / EU-DB | Wizard Schritt 4 + Engine |
| Begrenztes Risiko (Interaktion, Emotion, Deepfake) | Wizard Schritt 5 |
| Geringes Risiko (Fallback) | Engine |
| GPAI + Hinweis systemisches Risiko | Wizard Schritt 5 + Engine |

Zusätzlich (nicht in der PDF-Checkliste, bewusst behalten): Scope-Gatekeeper, Basisdaten, Texte öffentlichen Interesses / Redaktionshoheit, Art.-6-Abs.-3-Hilfsaufgabenfrage.

## 10. Erweiterungspunkte

- `logic/dsgvo.py`: DSGVO-Risikoanalyse
- Automatisierte Tests für `classify()` und Persistenz
- Striktere Validierung der Wizard-Eingaben (abschließende Beurteilung ist bereits Pflicht)
- Mehrsprachigkeit

## 11. Hinweise

- Keine Rechtsberatung; interne Risikoeinschätzung
- Klassifizierung regelbasiert und nachvollziehbar
- EU-Datenbank (Art. 71): derzeit noch im Aufbau – Tooltip im Wizard
- Transparenzpflichten: verbindlich seit 02.08.2026

## 12. Changelog

### 17.08.2026

- UI-Theme und PDF-Farben: Rot → Dunkelblau (`#003366`)
- Abschließende Beurteilung auf der Ergebnisseite (Begründung + Maßnahmen, Pflicht vor Speichern/PDF)
- Wizard speichert nicht mehr automatisch nach Klassifizierung
- `AssessmentState.from_dict()` für vereinfachtes Laden aus der Datenbank
- PDF-Abschnitt 4: Abschließende Beurteilung (Fachbereich)

### 13.08.2026

- PDF-Export: Emoji-/Unicode-Bereinigung; Session-Mutation beim Speichern behoben
- Abhängigkeit: `fpdf` → `fpdf2`
- Hochrisiko-Logik an Checkliste angepasst (Q1 **und** Q2)
- GPAI-Fragen im Wizard ergänzt
- Verständliche Infokästchen je Wizard-Schritt
- Rechtsquellen-Modul + Links in UI und PDF
- Transparenzhinweis „seit 02.08.2026“; Info zur EU-Datenbank
