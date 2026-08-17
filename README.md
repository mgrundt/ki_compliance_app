# KI Compliance Assessment

Diese Streamlit-Anwendung ist ein internes Governance-Tool zur strukturierten Klassifizierung von KI-Systemen nach dem EU AI Act. Das Projekt richtet sich an die Stadt Osnabrück und bietet eine regelbasierte, nachvollziehbare Bewertung von KI-Systemen mit Fokus auf Transparenz, Hochrisiko-Einstufung und verbotene KI-Praktiken.

## Projektziel

- Bewertung von KI-Systemen nach EU AI Act Art. 5, Art. 6, Anhang III sowie Art. 50
- Erkennung verbotener KI-Anwendungsfälle
- Abschließende fachliche Beurteilung mit Begründung und Maßnahmen (Pflicht vor Speichern/PDF)
- Aufbereitung der Ergebnisse in einer sachlichen Behördenoptik (Dunkelblau `#003366`)
- Persistente Speicherung der Assessment-Ergebnisse in SQLite
- Generierung eines PDF-Berichts für Governance und Dokumentation

## Architektur

- `app.py`: Streamlit-Einstiegspunkt und Seitenrouting
- `.streamlit/config.toml`: Theme (Primärfarbe Dunkelblau)
- `ui/`: Präsentationsschicht
  - `dashboard.py`
  - `wizard.py`
  - `result.py`
- `logic/`: Geschäftslogik und Datenmodelle
  - `ai_act.py`
  - `models.py`
- `utils/`: Hilfsfunktionen
  - `helpers.py`
  - `legal_sources.py`
- `assessments.db`: SQLite-Datenbank für persistente Assessments (lokal, nicht im Repo)

Ausführliche technische Dokumentation: [`TECHNICAL_DOCUMENTATION.md`](TECHNICAL_DOCUMENTATION.md)

## Installation

1. Python 3.10 oder neuer installieren.
2. In das Projektverzeichnis wechseln:

```bash
cd "c:\Users\grundt\OneDrive - Stadt Osnabrück\Pers\Python\ki_compliance_app"
```

3. Empfehlenswerte virtuelle Umgebung einrichten:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Abhängigkeiten installieren:

```bash
pip install -r requirements.txt
```

## Nutzung

### Lokaler Start

```bash
python -m streamlit run app.py --server.port 8502
```

Falls Port 8501 belegt ist, alternativ `--server.port 8502` (oder einen anderen freien Port) verwenden.

### Workflow

1. App im Browser öffnen (Dashboard).
2. Neues Assessment starten.
3. Wizard Schritt für Schritt ausfüllen.
4. Klassifizierung durchführen (automatische Bewertung).
5. Ergebnisse prüfen und **abschließende Beurteilung** ergänzen (Begründung + Maßnahmen, Pflicht).
6. Assessment speichern und PDF-Bericht exportieren.

## Code-Highlights

- Assessments werden als `AssessmentState`-Dataclass gelesen und gespeichert (`AssessmentState.from_dict()` beim Laden).
- `logic/ai_act.py` enthält die regelbasierte Klassifizierungslogik.
- `utils/helpers.py` verwaltet SQLite-Persistenz, PDF-Export und Pflichtvalidierung der abschließenden Beurteilung.
- `st.session_state` steuert den gesamten UI-Flow ohne globale Variablen.

## Hinweise

- Die Anwendung stellt keine rechtliche Beratung dar.
- Die Klassifikation ist als interne Risiko- und Compliance-Einschätzung gedacht.
- Ältere Assessments ohne abschließende Beurteilung müssen auf der Ergebnisseite ergänzt werden, bevor PDF-Export möglich ist.

## Weiterentwicklung

- Ergänzung von DSGVO-Analysen in `logic/dsgvo.py`
- Automatisierte Tests für die Logik und Persistenz
- Erweiterte Validierung der Wizard-Eingaben
- Internationalisierung und mehrsprachige Oberfläche

## Lizenz

Dieses Repository enthält keine Lizenzangaben. Bitte bei Veröffentlichung die passende Lizenz ergänzen.
