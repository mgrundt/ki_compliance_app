"""
Hilfsfunktionen für das KI-Compliance-Assessment.
Zuständig für Session-State-Initialisierung und SQLite-Datenbank-Persistenz.
"""

import json
import sqlite3
from datetime import datetime
import os
import streamlit as st

DB_FILE = "assessments.db"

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


def save_assessment(assessment_state, ai_act_result, dsgvo_result=None) -> bool:
    """
    Speichert ein komplettes Assessment in der SQLite-Datenbank.
    """
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Tiefere Objekte für die granulare Speicherung vorbereiten
        # (Nutzt __dict__, da es sich um Dataclasses handelt)
        full_export_data = {
            "assessment": assessment_state.__dict__,
            "ai_act_result": ai_act_result.__dict__ if ai_act_result else {},
            "dsgvo_result": dsgvo_result.__dict__ if dsgvo_result else {},
            "timestamp": timestamp
        }
        
        # Enums und komplexe Objekte im JSON-String bereinigen
        if ai_act_result and hasattr(ai_act_result, 'risk_class'):
            full_export_data["ai_act_result"]["risk_class"] = ai_act_result.risk_class.value
            
        if ai_act_result and ai_act_result.transparency_requirements:
            full_export_data["ai_act_result"]["transparency_requirements"] = [
                req.__dict__ for req in ai_act_result.transparency_requirements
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
    from fpdf import FPDF
    from datetime import datetime
    
    # Hilfsfunktion zur Bereinigung von inkompatiblen Unicode-Zeichen
    def clean_txt(text: str) -> str:
        if not text:
            return "-"
        text = text.replace("—", "-").replace("–", "-")
        return text.encode('latin1', 'replace').decode('latin1')
    
    # Hilfsfunktion für die Formatierung von Booleans im Protokoll
    def fmt_bool(val: bool) -> str:
        return "[ JA ]" if val else "[ NEIN ]"
    
    class CompliancePDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, clean_txt("Stadt Osnabrück - KI-Compliance-Assessment (EU AI Act)"), ln=1, align="R")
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
    pdf.cell(0, 12, clean_txt(f"Compliance-Bericht: {assessment.projektname}"), ln=1)
    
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
        bg_color, text_color = (255, 204, 204), (204, 0, 0)
    elif classification_label == "Hochrisiko":
        bg_color, text_color = (255, 229, 204), (204, 102, 0)
    elif classification_label == "Transparenzpflicht":
        bg_color, text_color = (204, 229, 255), (0, 102, 204)
        
    pdf.set_fill_color(*bg_color)
    pdf.set_text_color(*text_color)
    pdf.set_font("Helvetica", "B", 12)

    risk_label = None
    if hasattr(ai_act_result, "risk_class") and ai_act_result.risk_class is not None:
        risk_label = ai_act_result.risk_class.value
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
        
    # --- TRANSPARENZPFLICHTEN DETAILS ---
    if ai_act_result.transparency_requirements:
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "4. Spezifische Kennzeichnungsvorgaben (Art. 50 KI-VO)", ln=1)
        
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
    pdf.cell(0, 10, "5. Protokoll der Wizard-Eingaben (Antworten)", ln=1)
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
        ("Direkte oder unterschwellige Beeinflussung in schadhafter Weise?", assessment.ai_subliminal_harmful),
        ("Ausnutzung von Schwachstellen (Alter, Behinderung) in schadhafter Weise?", assessment.ai_exploits_vulnerability),
        ("Bewertung der Vertrauenswürdigkeit (Social Scoring)?", assessment.ai_social_scoring),
        ("Biometrische Daten zur Fernidentifizierung von Personen?", assessment.ai_biometric_identification)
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
        ("Sicherheitskomponente für ein harmonisiertes Produkt?", assessment.ai_sicherheitskomponente),
        ("Muss das System einer externen Konformitätsbewertung unterzogen werden?", assessment.ai_konformitaetsbewertung),
        ("Bereits gelistet in der offiziellen EU-Hochrisiko-Datenbank?", assessment.ai_eu_datenbank_gelistet),
        ("Anhang III: Biometrische Identifizierung?", assessment.ai_area_biometry),
        ("Anhang III: Verwaltung/Betrieb kritischer Infrastrukturen?", assessment.ai_area_critical),
        ("Anhang III: Allgemeine und berufliche Bildung?", assessment.ai_area_education),
        ("Anhang III: Beschäftigung, Personalmanagement und HR?", assessment.ai_area_employment),
        ("Anhang III: Zugang zu grundlegenden privaten/öffentlichen Diensten?", assessment.ai_area_public_services),
        ("Anhang III: Bereich Strafverfolgung?", assessment.ai_area_law_enforcement),
        ("Anhang III: Bereich Migration, Asyl und Grenzkontrolle?", assessment.ai_area_migration),
        ("Anhang III: Rechtspflege und demokratische Prozesse?", assessment.ai_area_justice)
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
        ("Direkte Interaktion mit natürlichen Personen (z.B. Chatbots)?", assessment.ai_nutzer_interaktion),
        ("Einsatz zur Emotionserkennung oder biometrischen Kategorisierung?", assessment.ai_emotionserkennung_kategorisierung),
        ("Erzeugung oder Manipulation von synthetischen Medien (Deepfakes)?", assessment.ai_deepfake),
        ("Generierung von Texten zu Angelegenheiten von öffentlichem Interesse?", assessment.ai_texte_oeffentliches_interesse),
        ("Ausnahme aktiv: Umfassende menschliche Redaktionshoheit vorhanden?", assessment.ai_menschliche_redaktionshoheit)
    ]
    for frage, status in transparenz_fragen:
        pdf.cell(160, 6, clean_txt(frage), ln=0)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(30, 6, fmt_bool(status), ln=1, align="R")
        pdf.set_font("Helvetica", "", 10)

    # --- SICHERER BINÄR-EXPORT ---
    try:
        raw_pdf_bytes = pdf.output()
        if raw_pdf_bytes is None:
            raw_pdf_bytes = pdf.output(dest='S')
        return bytes(raw_pdf_bytes)
    except Exception as pdf_export_error:
        print(f"Kritischer FPDF-Exportfehler: {pdf_export_error}")
        return bytes()