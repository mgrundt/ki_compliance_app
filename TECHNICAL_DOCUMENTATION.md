# KI Compliance Assessment – Technische Dokumentation

**Stand:** 26.08.2026  
**Status:** Alpha (interne Nutzung, keine Rechtsberatung)  
**Version:** 2.0 (Next.js + FastAPI + SQLite)

## 1. Überblick

Regelbasierte Einstufung von KI-Systemen nach dem EU AI Act (Verordnung (EU) 2024/1689) gemäß Checkliste Stadt Osnabrück.

### Kernfunktionen

- 5-Schritt-Wizard (Scope → Basisdaten → Verbot → Hochrisiko → Transparenz/GPAI)
- Deterministische Klassifizierung: Verboten / Hochrisiko / Transparenzpflicht / Minimales Risiko / Scope-Ausnahmen
- Abschließende fachliche Beurteilung (Pflicht vor Speichern/PDF)
- Persistenz in **SQLite**
- PDF-Bericht (PyMuPDF) inkl. Antwortenprotokoll
- Links zum [EU KI-VO Explorer](https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer)
- UI in Dunkelblau `#003366`

## 2. Tech Stack

| Schicht | Technologie |
|--------|-------------|
| Frontend | Next.js 15 (App Router), Tailwind CSS 4, Lucide, Shadcn-ähnliche UI-Primitives (Radix) |
| Backend | Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn |
| Datenbank | SQLite (`backend/ki_compliance.db`) |
| PDF | PyMuPDF (`pymupdf`); pypdf als Abhängigkeit vorhanden |

## 3. Projektstruktur

```
frontend/src/
  app/                 # Routen: /, /wizard, /result
  components/ui/       # Button, Card, Checkbox, Input …
  lib/api.ts           # API-Client
  lib/types.ts         # Assessment-Typen

backend/app/
  main.py              # FastAPI Entrypoint + CORS
  config.py            # Settings (.env)
  db.py / models.py    # SQLAlchemy + SQLite
  schemas.py           # Pydantic v2
  routers/api.py       # REST-Endpunkte
  services/
    classify.py        # AI-Act-Engine
    pdf_service.py     # PDF-Generierung
    legal_sources.py   # Explorer-Links

legacy/                # Streamlit-Vorgänger (Referenz)
```

## 4. API

| Methode | Pfad | Beschreibung |
|---------|------|--------------|
| GET | `/api/health` | Healthcheck |
| GET | `/api/meta/legal-sources` | Rechtsquellen-Metadaten |
| POST | `/api/classify` | Klassifizierung |
| GET | `/api/assessments` | Liste |
| GET | `/api/assessments/{id}` | Detail |
| POST | `/api/assessments` | Speichern/Update (gleicher Projektname) |
| DELETE | `/api/assessments/{id}` | Löschen |
| POST | `/api/assessments/pdf` | PDF aus Payload |
| GET | `/api/assessments/{id}/pdf` | PDF aus DB |

Pflicht beim Speichern/PDF: `abschliessende_beurteilung`, `abschliessende_massnahmen`, `projektname`.

## 5. Klassifizierungslogik

Portiert 1:1 aus der Streamlit-Engine (`legacy/logic/ai_act.py`):

1. **Scope:** kein Inferencing / nicht maschinengestützt → „Kein KI-System“
2. **Art. 2:** Forschung/Militär → „Vom Anwendungsbereich befreit“
3. **Art. 5:** eine Verbot-Frage = Ja → „Verboten“
4. **Hochrisiko:** (Sicherheitskomponente **UND** Konformitätsbewertung) **ODER** Anhang III **ODER** EU-DB (**ODER** `ai_rechtswirkung`)
   - Ausnahme Art. 6 Abs. 3: eng begrenzte Hilfsaufgabe → Transparenzpflicht (ohne EU-DB / Produktpfad)
5. **Art. 50 / GPAI:** Transparenzpflicht
6. **Fallback:** Minimales / geringes Risiko

GPAI ≥ 10^25 FLOPS: Hinweis auf systemisches Risiko.

## 6. Datenmodell (SQLite)

Datei: `backend/ki_compliance.db`  
Tabelle `assessments`:

| Spalte | Typ |
|--------|-----|
| id | INTEGER PK AI |
| projektname | VARCHAR(255) |
| fachbereich | VARCHAR(255) |
| classification | VARCHAR(128) |
| timestamp | DATETIME |
| raw_data | TEXT (JSON: assessment + ai_act_result) |

## 7. PDF-Abschnitte

1. Einstufung  
2. Projektdetails  
3. Maßnahmen (automatisch)  
4. Abschließende Beurteilung (Fachbereich)  
5. Kennzeichnungsvorgaben Art. 50 (falls vorhanden)  
6. Wizard-Protokoll  
7. Rechtsquellen  

## 8. Betrieb

```bash
# Backend (Port 8000)
cd backend
copy .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (Port 3000)
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

Umgebungsvariablen Backend: siehe `backend/.env.example`  
Frontend: `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`

## 9. Migration von Streamlit

- Alte App: `legacy/`
- Alte Root-`assessments.db` wird nicht automatisch übernommen; bei Bedarf JSON aus `raw_data` importieren
- Feldnamen und Klassifizierungslogik sind kompatibel

## 10. Changelog

### 26.08.2026 – v2 Rebuild

- Next.js Frontend + FastAPI Backend
- Persistenz weiterhin **SQLite** (kein MySQL)
- PDF mit PyMuPDF
- Streamlit-App nach `legacy/` verschoben
- Abschließende Beurteilung als Pflicht beibehalten
- Corporate-Theme Dunkelblau beibehalten

### 17.08.2026 – Streamlit (legacy)

- Abschließende Beurteilung, Theme-Farben, Pflichtvalidierung
