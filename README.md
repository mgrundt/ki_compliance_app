# KI Compliance Assessment

Regelbasierte Klassifizierung von KI-Systemen nach dem EU AI Act für die Stadt Osnabrück.

**Stack (v2):** Next.js (App Router) · Tailwind · Lucide · Shadcn-Style UI · FastAPI · Pydantic v2 · SQLite · PyMuPDF

Die frühere Streamlit-App liegt unter `legacy/` (Referenz).

## Architektur

```
ki_compliance_app/
├── frontend/          # Next.js App Router
├── backend/           # FastAPI + Klassifizierung + PDF + SQLite
├── legacy/            # alte Streamlit-App
├── README.md
└── TECHNICAL_DOCUMENTATION.md
```

## Voraussetzungen

- Node.js 20+
- Python 3.11+ (getestet auch mit 3.14)

## Schnellstart

### 1. Backend

```bash
cd backend
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API-Docs: http://127.0.0.1:8000/docs  
Datenbank: `backend/ki_compliance.db` (wird automatisch angelegt)

### 2. Frontend

```bash
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

App: http://localhost:3000

## Workflow

1. Dashboard → Neues Assessment
2. 5-Schritt-Wizard ausfüllen
3. Automatische Klassifizierung
4. **Abschließende Beurteilung** (Begründung + Maßnahmen, Pflicht)
5. Speichern in SQLite / PDF exportieren

## Hinweise

- Keine Rechtsberatung – interne Governance-Einschätzung
- Corporate-Farbe: `#003366`
- Rechtsquellen: [EU KI-VO Explorer](https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer)

Details: [`TECHNICAL_DOCUMENTATION.md`](TECHNICAL_DOCUMENTATION.md)
