# KI Compliance Assessment

Diese Streamlit-Anwendung ist ein internes Governance-Tool zur strukturierten Klassifizierung von KI-Systemen nach dem EU AI Act. Das Projekt richtet sich an die Stadt Osnabrück und bietet eine regelbasierte, nachvollziehbare Bewertung von KI-Systemen mit Fokus auf Transparenz, Hochrisiko-Einstufung und verbotene KI-Praktiken.

## Projektziel

- Bewertung von KI-Systemen nach EU AI Act Art. 5, Art. 6, Anhang III sowie Art. 50
- Erkennung verbotener KI-Anwendungsfälle
- Aufbereitung der Ergebnisse in einer sachlichen Behördenoptik
- Persistente Speicherung der Assessment-Ergebnisse in SQLite
- Generierung eines PDF-Berichts für Governance und Dokumentation

## Architektur

- `app.py`: Streamlit-Einstiegspunkt und Seitenrouting
- `ui/`: Präsentationsschicht
  - `dashboard.py`
  - `wizard.py`
  - `result.py`
- `logic/`: Geschäftslogik und Datenmodelle
  - `ai_act.py`
  - `models.py`
- `utils/`: Hilfsfunktionen
  - `helpers.py`
- `assessments.db`: SQLite-Datenbank für persistente Assessments
- `Transparenz_KI.md`: ergänzende Dokumentation zu Transparenzpflichten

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
pip install streamlit fpdf
```

## Nutzung

### Lokaler Start

```bash
streamlit run app.py
```

### Workflow

1. Öffne die App im Browser.
2. Starte ein neues Assessment im Dashboard.
3. Fülle den Wizard Schritt für Schritt aus.
4. Führe die Klassifizierung durch.
5. Prüfe die Ergebnisse und exportiere den PDF-Bericht bei Bedarf.

## Code-Highlights

- Alle Assessments werden als `AssessmentState`-Dataclass gelesen und gespeichert.
- `logic/ai_act.py` enthält die regelbasierte Klassifizierungslogik.
- `utils/helpers.py` verwaltet die SQLite-Persistenz und den PDF-Export.
- `st.session_state` steuert den gesamten UI-Flow ohne globale Variablen.

## Hinweise

- Die Anwendung stellt keine rechtliche Beratung dar.
- Die Klassifikation ist als interne Risiko- und Compliance-Einschätzung gedacht.
- Für die Veröffentlichung nach GitHub sollte ggf. ein `requirements.txt` ergänzt werden.

## Weiterentwicklung

- Ergänzung von DSGVO-Analysen in `logic/dsgvo.py`
- Automatisierte Tests für die Logik und Persistenz
- Erweiterte Validierung der Wizard-Eingaben
- Internationalisierung und mehrsprachige Oberfläche

## Lizenz

Dieses Repository enthält keine Lizenzangaben. Bitte bei Veröffentlichung die passende Lizenz ergänzen.
