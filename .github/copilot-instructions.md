
# KI-Compliance-Assessment – Coding Instructions for Copilot

## Projektziel

Diese Anwendung ist ein internes **Governance-Tool** zur strukturierten Klassifizierung von KI-Systemen nach:

* **EU AI Act**
* **DSGVO**

**Ziel:** Eine produktfähige, erweiterbare Architektur (kein Demo-Code).

---

## Architekturregeln (verbindlich)

Es gilt eine strikte Trennung der Zuständigkeiten:

* **UI:** `ui/`
* **Business-Logik:** `logic/`
* **Datenmodelle:** `logic/models.py`
* **Routing:** `app.py`

### Kernvorgaben:

1. **Keine Geschäftslogik im UI-Code.**
2. **Keine globalen Variablen:** State wird ausschließlich über `st.session_state` verwaltet.
3. **Datenstruktur:** Assessment-Daten werden als `dataclass` modelliert, nicht als Dictionary.
4. **Funktions-Design:** Funktionen müssen **klein**, **testbar** und **eindeutig benannt** sein.

---

## Projektstruktur

Die folgende Struktur ist zwingend einzuhalten:

```text
ki_compliance_app/
│
├── app.py              # Haupteinstiegspunkt & Routing
│
├── logic/              # Business-Logik
│   ├── ai_act.py       # Klassifizierungsregeln AI Act
│   ├── dsgvo.py        # Risikoindikatoren DSGVO
│   └── models.py       # Dataclasses & Typen
│
├── ui/                 # View-Komponenten
│   ├── dashboard.py    # Übersicht
│   ├── wizard.py       # Eingabemaske / Fragen-Flow
│   └── result.py       # Ergebnisanzeige
│
└── utils/              # Hilfsfunktionen (z.B. PDF-Export)

```

---

## State-Handling

* **Wizard-Steuerung:** Erfolgt über `st.session_state.wizard_step`.
* **Daten-Persistenz:** Die aktuelle Bewertung liegt in `st.session_state.assessment`.
* **Explizitheit:** Kein implizites State-Handling; alle Änderungen am State müssen nachvollziehbar sein.

---

## Logik-Vorgaben

### AI-Act-Logik

* **Deterministisch:** Klassifizierung erfolgt rein regelbasiert.
* **Keine Blackbox:** Keine KI/LLM-Logik für die Entscheidungsfindung nutzen.
* **Transparenz:** Jede Klassifizierung muss begründbar und nachvollziehbar sein.
* **Beispielprinzip:**
```python
if prohibited:
    classification = "Verboten"
elif high_risk:
    classification = "Hochrisiko"
elif transparency:
    classification = "Transparenzpflicht"
else:
    classification = "Minimales Risiko"

```



### DSGVO-Logik

Prüfung und Bestimmung von Risikoindikatoren:

* **Prüfpunkt:** Personenbezug, sensible Daten, automatisierte Entscheidung, Profiling, Drittlandübermittlung.
* **Ergebnis:** DSFA wahrscheinlich erforderlich, erhöhtes Risiko, Standardrisiko.
* **Wichtig:** Keine rechtliche Bewertung simulieren, nur strukturierte Risikoindikatoren ausgeben.

---

## UI & Code-Qualität

### UI-Vorgaben

* **Optik:** Seriöse Behördenoptik (Clean Design).
* **No-Go:** Keine verspielten Elemente.
* **Struktur:** Klar strukturierte Container, Wizard-Flow.
* **Logik:** Keine Inline-Logik innerhalb der UI-Komponenten.

### Code-Qualität

* **Typisierung:** Durchgehende Verwendung von Typannotationen (`Type Hints`).
* **Klarheit:** Eindeutige Funktionsnamen, keine unnötige Komplexität.
* **Pragmatismus:** Kein unnötiges Overengineering.

### Code-Kommentierung
* **Warum, nicht was:** Kommentare erklären die Intention hinter komplexen Entscheidungen, nicht den offensichtlichen Code-Fluss.
* **Docstrings:** Jede Funktion und Klasse in `logic/` muss einen kurzen Google-Style Docstring enthalten (Parameter, Rückgabetyp, Kurzbeschreibung).
* **Self-Documenting Code:** Priorisiere sprechende Variablen- und Funktionsnamen gegenüber erklärenden Kommentaren.
* **Referenzen:** Verweise in Kommentaren bei regulatorischen Logiken direkt auf die entsprechenden Artikel (z.B. `// Gemäß AI Act Art. 6`).

---

## Wichtige Verbote (Compliance-Check)

*  **Keine Logik** direkt im Streamlit-Formular implementieren.
*  **Keine Vermischung** von UI und Business-Logik.
*  **Kein Speichern** von State außerhalb von `st.session_state`.
*  **Keine "Magic Strings"** ohne zentrale Definition (z.B. in `models.py` oder Konstanten-Files).

