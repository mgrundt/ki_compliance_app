"""
Hilfsfunktionen für das KI-Compliance-Assessment.
Zuständig für Session-State-Initialisierung und SQLite-Datenbank-Persistenz.
"""

import copy
import json
import re
import sqlite3
from datetime import datetime
import os
import streamlit as st

DB_FILE = "assessments.db"

# Emojis/Symbole, die im PDF als "?" landen würden (Helvetica = Latin-1)
_EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001FAFF"  # Emojis & Symbole
    "\U00002700-\U000027BF"  # Dingbats
    "\U00002600-\U000026FF"  # Misc. Symbole (z. B. ⚠)
    "\U0000FE0F"             # Variation Selector
    "\U0000200D"             # Zero Width Joiner
    "]+",
    flags=re.UNICODE,
)


def clean_pdf_text(text) -> str:
    """Bereitet Text für Helvetica/Latin-1-PDFs auf (Emojis entfernen, Quotes normalisieren)."""
    if text is None or text == "":
        return "-"
    text = str(text)
    replacements = {
        "—": "-",
        "–": "-",
        "„": '"',
        "“": '"',
        "”": '"',
        "‚": "'",
        "‘": "'",
        "’": "'",
        "…": "...",
        "⚠": "",
        "ℹ": "",
        "📌": "",
        "❌": "",
        "✅": "",
        "🛑": "",
        "📋": "",
        "⏰": "",
        "🔔": "",
        "🛡": "",
        "🧭": "",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    text = _EMOJI_PATTERN.sub("", text)
    text = text.replace("**", "")
    text = text.encode("latin-1", "ignore").decode("latin-1")
    text = re.sub(r"[ \t]{2,}", " ", text).strip()
    return text or "-"

def init_db() -> None:
    """Initialisiert die SQLite-Datenbank und erstellt die Tabelle, falls nicht existent."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projektname TEXT NOT NULL,
            fachbereich TEXT,
            classification TEXT,
            timestamp TEXT,
            raw_data TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def initialize_session_state() -> None:
    """Initialisiert die globalen Variablen im Streamlit Session State und die DB."""
    if "page" not in st.session_state:
        st.session_state.page = "dashboard"
    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 0
    if "assessment_completed" not in st.session_state:
        st.session_state.assessment_completed = False
        
    # Datenbank beim App-Start initialisieren
    init_db()


def get_final_assessment_status(assessment_state) -> tuple[bool, list[str]]:
    """Prüft, ob die Pflichtfelder der abschließenden Beurteilung ausgefüllt sind."""
    missing = []
    begr = (getattr(assessment_state, "abschliessende_beurteilung", "") or "").strip()
    mass = (getattr(assessment_state, "abschliessende_massnahmen", "") or "").strip()
    if not begr:
        missing.append("Begründung der abschließenden Beurteilung")
    if not mass:
        missing.append("Geplante bzw. erforderliche Maßnahmen")
    return len(missing) == 0, missing


def validate_final_assessment(assessment_state) -> None:
    """Wirft ValueError, wenn Pflichtfelder der abschließenden Beurteilung fehlen."""
    complete, missing = get_final_assessment_status(assessment_state)
    if not complete:
        raise ValueError(
            "Pflichtfelder fehlen: "
            + ", ".join(missing)
            + ". Bitte ergänzen Sie die abschließende Beurteilung vor dem Speichern oder PDF-Export."
        )


def save_assessment(assessment_state, ai_act_result, dsgvo_result=None) -> bool:
    """
    Speichert ein komplettes Assessment in der SQLite-Datenbank.
    """
    validate_final_assessment(assessment_state)
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Kopie verwenden, damit Session-State-Objekte nicht mutiert werden
        # (direkte __dict__-Referenzen würden risk_class/transparency_requirements überschreiben)
        full_export_data = {
            "assessment": copy.deepcopy(assessment_state.__dict__),
            "ai_act_result": copy.deepcopy(ai_act_result.__dict__) if ai_act_result else {},
            "dsgvo_result": copy.deepcopy(dsgvo_result.__dict__) if dsgvo_result else {},
            "timestamp": timestamp
        }
        
        # Enums und komplexe Objekte im JSON-String bereinigen
        if ai_act_result and hasattr(ai_act_result, 'risk_class') and ai_act_result.risk_class is not None:
            risk = ai_act_result.risk_class
            full_export_data["ai_act_result"]["risk_class"] = risk.value if hasattr(risk, "value") else risk
            
        if ai_act_result and ai_act_result.transparency_requirements:
            full_export_data["ai_act_result"]["transparency_requirements"] = [
                copy.deepcopy(req.__dict__) if hasattr(req, "__dict__") else req
                for req in ai_act_result.transparency_requirements
            ]

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Wir prüfen, ob bereits ein Eintrag mit exakt diesem Projektnamen existiert (für Updates)
        # Alternativ könnte man eine ID im Session-State mitschreiben.
        cursor.execute(
            "SELECT id FROM assessments WHERE projektname = ?", 
            (assessment_state.projektname,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # Update des bestehenden Datensatzes
            cursor.execute("""
                UPDATE assessments 
                SET fachbereich = ?, classification = ?, timestamp = ?, raw_data = ?
                WHERE id = ?
            """, (
                assessment_state.fachbereich,
                ai_act_result.classification if ai_act_result else "Unbekannt",
                timestamp,
                json.dumps(full_export_data, ensure_ascii=False),
                existing[0]
            ))
        else:
            # Neuer Eintrag
            cursor.execute("""
                INSERT INTO assessments (projektname, fachbereich, classification, timestamp, raw_data)
                VALUES (?, ?, ?, ?, ?)
            """, (
                assessment_state.projektname,
                assessment_state.fachbereich,
                ai_act_result.classification if ai_act_result else "Unbekannt",
                timestamp,
                json.dumps(full_export_data, ensure_ascii=False)
            ))
            
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Fehler beim Speichern in DB: {e}")
        return False


def load_all_assessments() -> list:
    """
    Lädt eine Übersicht aller gespeicherten Assessments aus der Datenbank
    für die Anzeige im Dashboard.
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # Erlaubt Zugriff via Spaltennamen
        cursor = conn.cursor()
        cursor.execute("SELECT id, projektname, fachbereich, classification, timestamp FROM assessments ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        conn.close()
        
        assessments = []
        for row in rows:
            assessments.append({
                "filepath": str(row["id"]),  # Wir missbrauchen 'filepath' als ID, um Dashboard-Code nicht zu brechen
                "projektname": row["projektname"],
                "fachbereich": row["fachbereich"],
                "classification": row["classification"],
                "timestamp": row["timestamp"]
            })
        return assessments
    except Exception as e:
        print(f"Fehler beim Laden aus DB: {e}")
        return []


def load_assessment(db_id: str) -> dict:
    """
    Lädt das vollständige JSON-Datenkonstrukt eines bestimmten Assessments anhand der ID.
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT raw_data FROM assessments WHERE id = ?", (int(db_id),))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row[0])
        raise Exception("Datensatz nicht gefunden")
    except Exception as e:
        print(f"Fehler beim Laden des Einzel-Assessments: {e}")
        raise e


def delete_assessment(db_id: str) -> bool:
    """Löscht ein Assessment anhand seiner ID aus der Datenbank."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM assessments WHERE id = ?", (int(db_id),))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Fehler beim Löschen in DB: {e}")
        return False

def generate_pdf_report(assessment, ai_act_result, dsgvo_result=None) -> bytes:
    """
    Generiert einen vollständigen, strukturierten PDF-Bericht basierend auf den
    Eingaben und der Klassifizierung der Stadt Osnabrück.
    Bereinigt kritische Unicode-Zeichen für die Standard-Helvetica-Schriftart
    und listet am Ende alle Ja/Nein-Antworten der Wizard-Seiten detailliert auf.
    """
    validate_final_assessment(assessment)
    from fpdf import FPDF
    from datetime import datetime
    
    clean_txt = clean_pdf_text
    
    # Hilfsfunktion für die Formatierung von Booleans im Protokoll
    def fmt_bool(val: bool) -> str:
        return "[ JA ]" if val else "[ NEIN ]"
    
    class CompliancePDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, clean_txt("Stadt Osnabrück - KI-Risikoeinschätzung (EU KI-VO)"), ln=1, align="R")
            self.line(10, 18, 200, 18)
            self.ln(5)
            
        def footer(self):
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 10, f"Seite {self.page_no()}", align="C")

    pdf = CompliancePDF()
    pdf.add_page()
    
    # --- TITEL ---
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(0, 51, 102) # Dunkelblau
    pdf.cell(0, 12, clean_txt(f"KI-Risikoeinschätzung: {assessment.projektname}"), ln=1)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 6, clean_txt(f"Verantwortlicher Fachbereich: {assessment.fachbereich}"), ln=1)
    pdf.cell(0, 6, f"Erstellt am: {datetime.now().strftime('%d.%m.%Y %H:%M')}", ln=1)
    pdf.ln(5)
    
    # --- EINSTUFUNG ---
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "1. Einstufung nach EU AI Act", ln=1)
    
    bg_color = (240, 240, 240)
    text_color = (0, 0, 0)
    classification_label = ai_act_result.classification if hasattr(ai_act_result, "classification") else "Unbekannt"
    if classification_label == "Verboten":
        bg_color, text_color = (204, 220, 235), (0, 26, 51)
    elif classification_label == "Hochrisiko":
        bg_color, text_color = (220, 232, 245), (0, 51, 102)
    elif classification_label == "Transparenzpflicht":
        bg_color, text_color = (230, 240, 250), (0, 64, 128)
        
    pdf.set_fill_color(*bg_color)
    pdf.set_text_color(*text_color)
    pdf.set_font("Helvetica", "B", 12)

    risk_label = None
    if hasattr(ai_act_result, "risk_class") and ai_act_result.risk_class is not None:
        risk = ai_act_result.risk_class
        risk_label = risk.value if hasattr(risk, "value") else str(risk)
    elif hasattr(ai_act_result, "classification"):
        risk_label = ai_act_result.classification

    if not risk_label:
        risk_label = ai_act_result.classification if hasattr(ai_act_result, "classification") else "Unbekannt"

    pdf.cell(0, 10, clean_txt(f" Ermitteltes Risikoniveau: {risk_label}"), ln=1, fill=True)
    
    # Begründung
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 8, "Begründung:", ln=1)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, clean_txt(ai_act_result.reasoning))
    pdf.ln(5)
    
    # --- DETAILS ZUM SYSTEM ---
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "2. Projektdetails", ln=1)
    pdf.set_font("Helvetica", "", 10)
    
    details = [
        ("Geschäftszweck", assessment.zweck),
        ("Technische Funktionsweise", assessment.funktionsweise),
        ("Nutzungsart im Fachbereich", assessment.nutzungsart)
    ]
    for label, val in details:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, f"{label}:", ln=1)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, clean_txt(val))
        pdf.ln(2)
        
    # --- MAẞNAHMEN & ANFORDERUNGEN ---
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "3. Erforderliche Maßnahmen und Handlungspflichten", ln=1)
    pdf.set_font("Helvetica", "", 10)
    
    if ai_act_result.requirements:
        for req in ai_act_result.requirements:
            pdf.multi_cell(0, 5, f"- {clean_txt(req)}")
            pdf.ln(1)
    else:
        pdf.cell(0, 6, "Keine spezifischen Maßnahmen definiert.", ln=1)

    # --- ABSCHLIESSENDE BEURTEILUNG (FACHBEREICH) ---
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "4. Abschließende Beurteilung (Fachbereich)", ln=1)
    pdf.set_text_color(0, 0, 0)

    beurteilung = getattr(assessment, "abschliessende_beurteilung", "") or ""
    massnahmen = getattr(assessment, "abschliessende_massnahmen", "") or ""

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 8, "Begründung:", ln=1)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0, 5,
        clean_txt(beurteilung) if beurteilung.strip() else "Noch nicht dokumentiert.",
    )
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 8, "Geplante bzw. erforderliche Maßnahmen:", ln=1)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0, 5,
        clean_txt(massnahmen) if massnahmen.strip() else "Noch nicht dokumentiert.",
    )
        
    # --- TRANSPARENZPFLICHTEN DETAILS ---
    if ai_act_result.transparency_requirements:
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "5. Spezifische Kennzeichnungsvorgaben (Art. 50 KI-VO)", ln=1)
        
        for idx, t_req in enumerate(ai_act_result.transparency_requirements, 1):
            if isinstance(t_req, dict):
                req_category = t_req.get("category", "-")
                req_requirement = t_req.get("requirement", "-")
                req_placement = t_req.get("placement", "")
                req_wording = t_req.get("wording_suggestion", "")
            else:
                req_category = t_req.category if hasattr(t_req, 'category') else "-"
                req_requirement = t_req.requirement if hasattr(t_req, 'requirement') else "-"
                req_placement = t_req.placement if hasattr(t_req, 'placement') else ""
                req_wording = t_req.wording_suggestion if hasattr(t_req, 'wording_suggestion') else ""

            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(0, 51, 102)
            pdf.cell(0, 8, f"Typ {idx}: {clean_txt(req_category)}", ln=1)
            pdf.set_text_color(0, 0, 0)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(40, 6, "Anforderung:", ln=1)
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5, clean_txt(req_requirement))
            pdf.ln(1)
            
            if req_placement:
                pdf.set_font("Helvetica", "B", 10)
                pdf.cell(40, 6, "Platzierung:", ln=1)
                pdf.set_font("Helvetica", "", 10)
                pdf.multi_cell(0, 5, clean_txt(req_placement))
                pdf.ln(1)
                
            if req_wording:
                pdf.set_font("Helvetica", "B", 10)
                pdf.cell(40, 6, "Formulierungshilfe:", ln=1)
                pdf.set_font("Helvetica", "I", 10)
                pdf.set_text_color(80, 80, 80)
                pdf.multi_cell(0, 5, clean_txt(req_wording))
                pdf.set_text_color(0, 0, 0)
            
            pdf.ln(4)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(4)

    # --- NEU: ANTWORTEN-PROTOKOLL FÜR MAXIMALE NACHVOLLZIEHBARKEIT ---
    pdf.add_page() # Startet das Protokoll auf einer frischen Seite
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "6. Protokoll der Wizard-Eingaben (Antworten)", ln=1)
    pdf.ln(2)

    # Gruppe 1: Rolle
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(245, 245, 245)
    pdf.cell(0, 6, " Organisatorische Rolle", ln=1, fill=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(160, 6, clean_txt("Nutzung geplant in der einzig zulässigen Rolle als 'Betreiber'?"), ln=0)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(30, 6, fmt_bool(assessment.ai_role_betreiber), ln=1, align="R")
    pdf.ln(2)

    # Gruppe 2: Verbotene Systeme
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, " Unzulässige Praktiken / Verbotene Systeme (Art. 5 KI-VO)", ln=1, fill=True)
    pdf.set_font("Helvetica", "", 10)
    
    verbotene_fragen = [
        ("Beeinflusst das System direkt oder unterschwellig beteiligte Personen in schadhafter Weise?", assessment.ai_subliminal_harmful),
        ("Adressiert das System Alter oder Behinderung in schadhafter Weise?", assessment.ai_exploits_vulnerability),
        ("Bewertet das System die Vertrauenswürdigkeit einer Person (Social Scoring)?", assessment.ai_social_scoring),
        ("Verwendet das System biometrische Daten zur Identifizierung von Personen?", assessment.ai_biometric_identification),
    ]
    for frage, status in verbotene_fragen:
        pdf.cell(160, 6, clean_txt(frage), ln=0)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(30, 6, fmt_bool(status), ln=1, align="R")
        pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)

    # Gruppe 3: Hochrisiko Kriterien
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, " Hochrisiko-Kriterien (Art. 6 & Anhang III)", ln=1, fill=True)
    pdf.set_font("Helvetica", "", 10)
    
    hochrisiko_fragen = [
        ("Sicherheitskomponente nach EU-Harmonisierungsrecht?", assessment.ai_sicherheitskomponente),
        ("Konformitätsbewertung durch Dritte erforderlich?", assessment.ai_konformitaetsbewertung),
        ("Anhang III a: Biometrische Identifizierung?", assessment.ai_area_biometry),
        ("Anhang III b: Kritische Infrastrukturen?", assessment.ai_area_critical),
        ("Anhang III c: Bildung?", assessment.ai_area_education),
        ("Anhang III d: Beschäftigung/Personalmanagement?", assessment.ai_area_employment),
        ("Anhang III e: Grundlegende private/öffentliche Dienste?", assessment.ai_area_public_services),
        ("Anhang III f: Strafverfolgung?", assessment.ai_area_law_enforcement),
        ("Anhang III g: Migration, Asyl, Grenzkontrolle?", assessment.ai_area_migration),
        ("Anhang III h: Rechtspflege/demokratische Prozesse?", assessment.ai_area_justice),
        ("In EU-Datenbank für Hochrisiko-KI-Systeme gelistet?", assessment.ai_eu_datenbank_gelistet),
    ]
    for frage, status in hochrisiko_fragen:
        pdf.cell(160, 6, clean_txt(frage), ln=0)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(30, 6, fmt_bool(status), ln=1, align="R")
        pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)

    # Gruppe 4: Transparenzpflichten
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, " Spezifische Transparenzkriterien (Art. 50 KI-VO)", ln=1, fill=True)
    pdf.set_font("Helvetica", "", 10)
    
    transparenz_fragen = [
        ("Interaktion mit natürlichen Personen?", assessment.ai_nutzer_interaktion),
        ("Emotionserkennung oder biometrische Kategorisierung?", assessment.ai_emotionserkennung_kategorisierung),
        ("Deepfake-Inhalte (Personen/Orte/Gegenstände verwechselbar)?", assessment.ai_deepfake),
        ("Texte von öffentlichem Interesse (Zusatzfrage)?", assessment.ai_texte_oeffentliches_interesse),
        ("Menschliche Redaktionshoheit (Ausnahme)?", assessment.ai_menschliche_redaktionshoheit),
    ]
    for frage, status in transparenz_fragen:
        pdf.cell(160, 6, clean_txt(frage), ln=0)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(30, 6, fmt_bool(status), ln=1, align="R")
        pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)

    # Gruppe 5: GPAI
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, " Modelle für allgemeine Zwecke (GPAI)", ln=1, fill=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(160, 6, clean_txt("GPAI-Modell im Einsatz?"), ln=0)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(30, 6, fmt_bool(assessment.ai_gpai), ln=1, align="R")
    pdf.set_font("Helvetica", "", 10)
    if assessment.ai_gpai and assessment.ai_gpai_flops:
        pdf.cell(160, 6, clean_txt(f"Trainingskapazität (FLOPS): {assessment.ai_gpai_flops:.0e}"), ln=1)
        pdf.cell(160, 6, clean_txt("Systemisches Risiko (> 10^25 FLOPS)?"), ln=0)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(30, 6, fmt_bool(assessment.ai_gpai_flops >= 1e25), ln=1, align="R")
        pdf.set_font("Helvetica", "", 10)

    # --- RECHTSQUELLEN ---
    from utils import legal_sources

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "6. Rechtsquellen (EU KI-VO)", ln=1)
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(
        0,
        5,
        clean_txt(
            "Offizieller Text der Verordnung (EU) 2024/1689 im AI Act Explorer der Europaeischen Kommission."
        ),
    )
    pdf.ln(2)

    pdf_sources = [
        ("EU KI-VO Explorer", legal_sources.EXPLORER_URL),
        ("Art. 2 - Anwendungsbereich", legal_sources.article_url(2)),
        ("Art. 3 - Begriffsbestimmungen", legal_sources.article_url(3)),
        ("Art. 5 - Verbotene Praktiken", legal_sources.article_url(5)),
        ("Art. 6 - Hochrisiko-Einstufung", legal_sources.article_url(6)),
        ("Anhang III - Hochrisiko-Bereiche", legal_sources.annex_url(3)),
        ("Art. 50 - Transparenzpflichten", legal_sources.article_url(50)),
        ("Art. 51 - GPAI systemisches Risiko", legal_sources.article_url(51)),
        ("Art. 71 - EU-Datenbank", legal_sources.article_url(71)),
    ]
    for label, url in pdf_sources:
        pdf.set_text_color(0, 51, 153)
        pdf.cell(0, 5, clean_txt(label), ln=1, link=url)
    pdf.set_text_color(0, 0, 0)

    # --- SICHERER BINÄR-EXPORT ---
    try:
        raw_pdf_bytes = pdf.output()
        if raw_pdf_bytes is None:
            raw_pdf_bytes = pdf.output(dest='S')
        return bytes(raw_pdf_bytes)
    except Exception as pdf_export_error:
        print(f"Kritischer FPDF-Exportfehler: {pdf_export_error}")
        return bytes()