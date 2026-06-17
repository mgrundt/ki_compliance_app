# Coding Guidelines für Streamlit & Python

Damit der generierte Code stabil läuft und dem Stil einer sachlichen Behördenanwendung entspricht.

## 1. Streamlit-Spezifische Regeln
* **Keine verschachtelten `st.write` oder unkontrollierten State-Modifikationen** während des Widget-Renderings.
* **Widgets & Keys:** Verwende für Inputs eindeutige Keys, aber weise Werte direkt dem `st.session_state.assessment`-Objekt zu, um Diskrepanzen zu vermeiden.
* **Design-Vorgabe:** Sachliche Behördenoptik. Keine Emojis in Buttons oder Überschriften. Nutze `st.columns` für saubere Formular-Layouts. Verwende Standard-Streamlit-Komponenten ohne exzessives Custom-CSS.

## 2. Python & Typisierung
* **Strikte Typisierung:** Jede neue Funktion *muss* Typanmerkungen (Type Hints) für Parameter und Rückgabewerte besitzen.
* **Docstrings:** Jede Funktion erhält einen prägnanten One-Liner-Docstring.
* **Fehlerbehandlung:** Datenbankzugriffe in `utils/helpers.py` immer in `try-except`-Blöcke fassen und Fehler sauber abfangen (ggf. via `st.error` an die UI melden, nicht die App abstürzen lassen).
* **Strings:** Nutze f-Strings für Formatierungen.

## 3. PDF-Generierung (`fpdf`)
* Da die Standard-Schriftart Helvetica verwendet wird, müssen alle ausgelesenen Textfelder vor der Übergabe an `fpdf` mittels einer Hilfsfunktion von non-latin1-Zeichen (oder speziellen Anführungszeichen) bereinigt werden, um `UnicodeEncodeError` zu verhindern.

## 4. Umgang mit dem Changelog (`.copilot/changelog.md`)
* Vor jeder Code-Generierung oder Refactoring-Maßnahme ist die `.copilot/changelog.md` zu analysieren, um den Kontext bereits implementierter Features zu wahren.
* Code darf niemals so generiert werden, dass er historische, im Changelog als "Fixed" oder "Added" dokumentierte Logiken (wie z.B. die spezifischen AI Act Ausnahmen oder das PDF-Sonderzeichen-Handling) durch Unachtsamkeit wieder rückgängig macht.