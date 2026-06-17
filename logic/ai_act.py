"""
Logik zur Klassifizierung nach dem EU AI Act.
Rein regelbasiertes System gemäß der KI-Checkliste der Stadt Osnabrück.
"""

from logic.models import AssessmentState, AIActResult, RiskClass, TransparencyRequirement

def classify(assessment: AssessmentState) -> AIActResult:
    """
    Klassifiziert das KI-System deterministisch anhand der gesetzlichen Kriterien
    und der spezifischen Osnabrücker Vorgaben aus der Checkliste.
    """
    
    classification = "Minimales Risiko"
    risk_class = RiskClass.GERING
    reasoning_parts = []
    requirements = []
    transparency_reqs = []

    # ============================================================================
    # SCOPE-GATEKEEPER: Art. 3 / Art. 2
    # ============================================================================
    if not assessment.ai_is_machine_based or not assessment.ai_is_inferencing:
        return AIActResult(
            classification="Kein KI-System",
            reasoning=(
                "Das System fällt nicht unter den KI-Begriff des Art. 3(1), da es entweder nicht maschinengestützt "
                "oder nicht inferierend ist."
            ),
            risk_class=RiskClass.GERING,
            requirements=[
                "ℹ️ Kein AI Act-Anwendungsfall: Kein maschinengestütztes Inferencing-System.",
                "📌 Empfehlung: Dokumentieren Sie die Abgrenzung als Nicht-KI-System in der Projektakte."
            ]
        )

    if assessment.ai_exemption_research_or_military:
        return AIActResult(
            classification="Vom Anwendungsbereich befreit",
            reasoning=(
                "Das System ist nach Art. 2 aufgrund ausschließlicher Forschungs- oder Militär-/Sicherheitsverwendung ausgenommen."
            ),
            risk_class=RiskClass.GERING,
            requirements=[
                "ℹ️ Ausschluss nach Art. 2: Forschung oder nationale Sicherheit/Militär.",
                "📌 Dokumentieren Sie den Ausnahmefall und den begrenzten Einsatzkontext.",
            ]
        )

    # ============================================================================
    # ROLLE: BETREIBER-PRÜFUNG (OSNABRÜCK VORGABE)
    # ============================================================================
    if not assessment.ai_role_betreiber:
        reasoning_parts.append("⚠️ Nicht zulässige Rolle: Das System wird nicht in der Betreiberrolle geplant.")
        requirements.append("❌ WICHTIG: Alle anderen Rollen außer der Betreiberrolle ziehen umfangreiche Pflichten nach sich und werden bei der Stadt Osnabrück NICHT zugelassen.")

    # ============================================================================
    # 1. PRÜFUNG: UNZULÄSSIGE PRAKTIKEN (VERBOTENE SYSTEME)
    # ============================================================================
    if (assessment.ai_subliminal_harmful or 
        assessment.ai_exploits_vulnerability or 
        assessment.ai_social_scoring or 
        assessment.ai_biometric_identification):
        
        classification = "Verboten"
        risk_class = RiskClass.VERBOTEN
        
        if assessment.ai_subliminal_harmful:
            reasoning_parts.append("Das System nutzt unzulässige unterschwellige, schadhafte Beeinflussung.")
        if assessment.ai_exploits_vulnerability:
            reasoning_parts.append("Das System beutet schadhaft die Vulnerabilität spezifischer Gruppen (Alter/Behinderung) aus.")
        if assessment.ai_social_scoring:
            reasoning_parts.append("Das System führt ein unzulässiges Social Scoring von Personen durch.")
        if assessment.ai_biometric_identification:
            reasoning_parts.append("Das System nutzt biometrische Daten zur Identifizierung von Personen.")
            
        requirements.append("❌ Das System darf NICHT eingesetzt werden (Verbotenes System nach Art. 5 EU AI Act).")

    # ============================================================================
    # 2. PRÜFUNG: HOCHRISIKO-SYSTEME
    # ============================================================================
    elif (assessment.ai_sicherheitskomponente or 
          assessment.ai_konformitaetsbewertung or 
          assessment.ai_eu_datenbank_gelistet or
          assessment.ai_area_biometry or 
          assessment.ai_area_critical or 
          assessment.ai_area_education or 
          assessment.ai_area_employment or 
          assessment.ai_area_public_services or 
          assessment.ai_area_law_enforcement or 
          assessment.ai_area_migration or 
          assessment.ai_area_justice or 
          assessment.ai_rechtswirkung):
        
        is_annex_3 = any([
            assessment.ai_area_biometry,
            assessment.ai_area_critical,
            assessment.ai_area_education,
            assessment.ai_area_employment,
            assessment.ai_area_public_services,
            assessment.ai_area_law_enforcement,
            assessment.ai_area_migration,
            assessment.ai_area_justice
        ])
        
        is_high_risk_trigger = (
            assessment.ai_sicherheitskomponente or 
            assessment.ai_konformitaetsbewertung or 
            assessment.ai_eu_datenbank_gelistet or 
            is_annex_3 or 
            assessment.ai_rechtswirkung
        )

        if (is_high_risk_trigger and 
            assessment.ai_is_narrow_auxiliary_task and 
            not assessment.ai_eu_datenbank_gelistet):

            classification = "Transparenzpflicht"
            risk_class = RiskClass.BEGRENZT
            reasoning_parts.append(
                "Das System hätte normalerweise einen Hochrisiko-Auslöser, wird aber nach Art. 6 Abs. 3 als eng begrenzte Hilfsaufgabe behandelt."
            )
            reasoning_parts.append(
                "Self-Downgrading gilt nur ohne EU-Datenbank-Eintrag und bei klarer Dokumentation der engen Unterstützungsaufgabe."
            )
            requirements.append(
                "⚠️ Art. 6 Abs. 3 Guardrail: Das System wird auf begrenztes Risiko herabgestuft, aber es besteht weiterhin hohe Dokumentationspflicht."
            )
            requirements.append(
                "📌 Haftungshinweis 2026: Betreiber müssen die enge Eingrenzung der Aufgabe technisch und organisatorisch nachweisen."
            )
            requirements.append(
                "📂 Dokumentationspflicht: Protokollieren Sie Zweck, Grenzen und Überwachungsmechanismen der Hilfsaufgabe."
            )
        else:
            classification = "Hochrisiko"
            risk_class = RiskClass.HOCHRISIKO

            if assessment.ai_sicherheitskomponente or assessment.ai_konformitaetsbewertung:
                reasoning_parts.append("Das System ist eine Sicherheitskomponente eines Produkts bzw. unterliegt einer Konformitätsbewertung (Art. 6 Abs. 1).")
            if assessment.ai_eu_datenbank_gelistet:
                reasoning_parts.append("Das KI-System ist bereits offiziell in der EU-Datenbank für Hochrisiko-Systeme gelistet.")
            if is_annex_3:
                reasoning_parts.append("Das System fällt unter die Hochrisiko-Einsatzbereiche von Anhang III.")

            requirements.append("🛑 Der Einsatz von als Hochrisikosystem klassifizierten KI-Systemen ist bei der Stadt Osnabrück nicht zulässig.")
            requirements.append("📋 Sollte eine Ausnahme geprüft werden, gelten umfassende Dokumentations-, Risikomanagement- und CE-Konformitätspflichten.")

    # ============================================================================
    # 3. PRÜFUNG: BEGRENZTES RISIKO (TRANSPARENZPFLICHTEN GEMÄß ART. 50 / LEITFADEN)
    # ============================================================================
    elif (assessment.ai_nutzer_interaktion or 
          assessment.ai_emotionserkennung_kategorisierung or 
          assessment.ai_deepfake or 
          assessment.ai_texte_oeffentliches_interesse or
          assessment.ai_gpai):
        
        classification = "Transparenzpflicht"
        risk_class = RiskClass.BEGRENZT
        reasoning_parts.append("Das System löst spezifische Transparenz- und Kennzeichnungspflichten aus (Art. 50 KI-VO).")
        
        # Hinweis auf die gesetzliche Frist aus der Handreichung
        requirements.append("⏰ **Frist-Hinweis:** Die Transparenzverpflichtungen treten spätestens ab dem 2. August 2026 verbindlich in Kraft.")

        # Fall A: Interaktion (Chatbots)
        if assessment.ai_nutzer_interaktion:
            transparency_reqs.append(TransparencyRequirement(
                category="Interaktion mit natürlichen Personen (Chatbots)",
                requirement="Nutzer müssen aktiv und unmissverständlich vor/bei der ersten Interaktion informiert werden, dass sie mit einer KI kommunizieren.",
                placement="Direkt beim Start des Chatfensters / der Anwendung.",
                wording_suggestion="„Sie sprechen mit einem automatisierten Kundenservice-Assistenten.“"
            ))

        # Fall B: Deepfakes
        if assessment.ai_deepfake:
            transparency_reqs.append(TransparencyRequirement(
                category="Synthetische Inhalte (Deepfakes)",
                requirement="Es muss zwingend offengelegt werden, dass die Bild-, Ton- oder Videoinhalte künstlich erzeugt oder manipuliert wurden (sofern nicht rein fiktional/satirisch).",
                placement="Gut sichtbar am Inhalt (Wasserzeichen, permanenter Text oder maschinenlesbare Metadaten).",
                wording_suggestion="„Dieser Inhalt wurde künstlich generiert / manipuliert.“"
            ))

        # Fall C: Texte von öffentlichem Interesse (mit der Differenzierung der Redaktionshoheit)
        if assessment.ai_texte_oeffentliches_interesse:
            if assessment.ai_menschliche_redaktionshoheit:
                # Ausnahme greift!
                reasoning_parts.append("Für Texte von öffentlichem Interesse greift die Ausnahme der menschlichen Kontrolle, da eine umfassende redaktionelle Überarbeitung stattfindet.")
                transparency_reqs.append(TransparencyRequirement(
                    category="Texte von öffentlichem Interesse (Menschliche Kontrolle)",
                    requirement="Keine gesetzliche Kennzeichnungspflicht für den Bürger, da die Redaktionshoheit beim Menschen liegt. Die Übernahme der redaktionellen Verantwortung muss jedoch intern dokumentiert werden.",
                    placement="Interne Projektdokumentation",
                    wording_suggestion="„Erstellt mit Assistenz von [Tool-Name], geprüft durch die Redaktion der Stadt Osnabrück.“ (Optional für maximale Transparenz)"
                ))
            else:
                # Keine Ausnahme -> Harte Kennzeichnungspflicht!
                reasoning_parts.append("Da die Texte von öffentlichem Interesse ungeprüft oder nur leicht korrigiert (Copy & Paste) veröffentlicht werden, gilt eine strikte Kennzeichnungspflicht.")
                transparency_reqs.append(TransparencyRequirement(
                    category="Texte von öffentlichem Interesse (Ungeprüft/Kopiert)",
                    requirement="Da der Text weitgehend unverändert übernommen wird, gilt eine Art 'Zitierpflicht'. Die KI-Herkunft muss für die Öffentlichkeit zwingend transparent gemacht werden.",
                    placement="In der Fußzeile, im Einleitungstext oder im Impressum der Publikation.",
                    wording_suggestion="„Dieser Text wurde automatisiert mittels Künstlicher Intelligenz erstellt.“"
                ))

        if assessment.ai_gpai:
            transparency_reqs.append(TransparencyRequirement(
                category="Allgemeines KI-Modell (GPAI)",
                requirement="Für Betreiber gelten die Basis-Transparenzregelungen bezüglich des zugrundeliegenden Modells.",
                placement="System-Dokumentation"
            ))

        requirements.append("🔔 Die Verantwortung für die Einhaltung der Barrierefreiheit und die korrekte Platzierung der Kennzeichnung liegt beim einsetzenden Fachbereich.")
        requirements.append("⚠️ **Sanktionsrisiko:** Verstöße gegen die Kennzeichnungspflichten können mit Geldbußen von bis zu 15 Mio. EUR oder 3 % des weltweiten Umsatzes geahndet werden.")
        requirements.append("🛡️ Schulungsmaßnahme: Alle relevanten Nutzer müssen die KI-Basisschulung in SoSafe absolvieren.")

    # ============================================================================
    # 4. FALLBACK: GERINGES RISIKO
    # ============================================================================
    else:
        reasoning_parts.append("Das System erfüllt keine Kriterien für verbotene, hochriskante oder transparenzpflichtige Systeme.")
        requirements.append("✅ Keine spezifischen Pflichten nach dem EU AI Act. Das System gilt als System mit geringem Risiko und unterliegt keinen Regulierungsvorschriften.")
        requirements.append("🛡️ Schulungsmaßnahme: Die Nutzer müssen die KI-Basisschulung in SoSafe absolvieren.")

    # Textliche Begründung zusammenfügen
    reasoning = " ".join(reasoning_parts) if reasoning_parts else "Regelbasierte Einstufung abgeschlossen."

    if risk_class != RiskClass.GERING:
        requirements.append(
            "🧭 Art. 99 Abs. 6 Hinweis: Berücksichtigen Sie das KMU-Vergaberadar bei der Beschaffung von KI-Systemen."
        )

    return AIActResult(
        classification=classification,
        reasoning=reasoning,
        risk_class=risk_class,
        requirements=requirements,
        transparency_requirements=transparency_reqs
    )