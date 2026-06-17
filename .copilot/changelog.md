# Changelog

All notable changes to this project will be documented in this file.
This project adheres to the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

## [1.1.0] - 2026-06-17
### Added
- Scope-Gatekeeper (Art. 3) als Schritt 0 im Wizard.
- Self-Downgrading-Logik (Art. 6 Abs. 3) mit enger Hilfsaufgaben-Prüfung.
- Haftungswarnungen (Stand 2026) für die Self-Downgrading-Entscheidung.
- KMU-Privileg im Vergaberadar (Art. 99 Abs. 6) als Ergebnis-Hinweis.

### Changed
- `ui/wizard.py` von 4 auf 5 Schritte erhöht.
- `logic/ai_act.py` um vorzeitige Abbrüche ergänzt (Scope-Gatekeeper, Ausnahmen nach Art. 2).

### Fixed
- PDF-Risikoniveau-Anzeige in `utils/helpers.py` korrigiert.

## [1.0.0] - 2026-06-16
### Added
- Basis-Version mit Dashboard, 4-Schritt-Wizard, SQLite und PDF-Export.
