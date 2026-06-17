# System-Architektur & Konventionen – KI Compliance App

Dieses Dokument definiert die strukturellen Leitplanken für GitHub Copilot. Abweichungen von diesen Mustern sind zu vermeiden.

## 1. Tech-Stack & Framework-Spezifika
* **Frontend/Framework:** Streamlit (Python).
* **Datenhaltung:** SQLite (`assessments.db`) für Persistenz; In-Memory-Zustand via `st.session_state`.
* **Reporting:** PDF-Generierung mittels `fpdf`.

## 2. Schichtenarchitektur (Strict Separation of Concerns)
Die Anwendung ist strikt in drei Schichten unterteilt. Code darf nicht außerhalb seiner Schicht agieren:

1. **Präsentationsschicht (`ui/`):**
   * Reine Anzeige- und Eingabelogik.
   * Keine Berechnungen zum EU AI Act oder Risikoeinstufungen hier durchführen!
   * Interaktionen rufen Funktionen aus `logic/` oder `utils/` auf.
2. **Logikschicht (`logic/`):**
   * Enthält die deterministische, regelbasierte Klassifizierung (`ai_act.py`).
   * Ist vollständig unabhängig von Streamlit (`import streamlit` ist in `logic/` verboten!).
   * Arbeitet ausschließlich mit den in `models.py` definierten Dataclasses.
3. **Hilfsschicht (`utils/`):**
   * Übernimmt E/A-Operationen (SQLite CRUD, PDF-Generierung via `fpdf`).
   * Verwaltet die Initialisierung des Session-State.

## 3. Zustandsverwaltung (Session State)
* **Keine globalen Variablen:** Der gesamte Anwendungsstatus liegt in `st.session_state`.
* **Zentrale Keys:**
  * `st.session_state.page`: Steuert das Routing (`dashboard`, `wizard`, `result`).
  * `st.session_state.assessment`: Instanz der Dataclass `AssessmentState`.
  * `st.session_state.ai_act_result`: Instanz der Dataclass `AIActResult`.
  * `changelog.md`: Dokumentiert die historische Entwicklung der Logik und Architektur-Entscheidungen. Copilot MUSS dieses File vor jeder Code-Generierung lesen, um den aktuellen Entwicklungsstand zu verstehen und bestehende Logik nicht fälschlicherweise zu überschreiben.