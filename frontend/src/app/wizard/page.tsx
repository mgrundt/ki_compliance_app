"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, Loader2 } from "lucide-react";
import { CheckboxField } from "@/components/checkbox-field";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Textarea } from "@/components/ui/input";
import { api } from "@/lib/api";
import { AssessmentInput, WIZARD_STEPS, emptyAssessment } from "@/lib/types";

export default function WizardPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [assessment, setAssessment] = useState<AssessmentInput>(emptyAssessment());
  const [sources, setSources] = useState<{ label: string; url: string }[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const raw = localStorage.getItem("ki_assessment");
    if (raw) {
      try {
        setAssessment({ ...emptyAssessment(), ...JSON.parse(raw) });
      } catch {
        /* ignore */
      }
    }
  }, []);

  useEffect(() => {
    localStorage.setItem("ki_assessment", JSON.stringify(assessment));
  }, [assessment]);

  useEffect(() => {
    api.legalSources().then((meta) => {
      setSources(meta.wizard_step_sources[String(step)] || []);
    }).catch(() => setSources([]));
  }, [step]);

  const progress = ((step + 1) / WIZARD_STEPS.length) * 100;

  function patch<K extends keyof AssessmentInput>(key: K, value: AssessmentInput[K]) {
    setAssessment((prev) => ({ ...prev, [key]: value }));
  }

  const canNext = useMemo(() => {
    if (step === 1) return Boolean(assessment.projektname.trim());
    return true;
  }, [step, assessment.projektname]);

  async function classifyAndGo() {
    if (!assessment.projektname.trim() || !assessment.zweck.trim()) {
      setError("Bitte mindestens Name und Zweck in Schritt 2 ausfüllen.");
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const { result } = await api.classify(assessment);
      localStorage.setItem("ki_result", JSON.stringify(result));
      router.push("/result");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Klassifizierung fehlgeschlagen");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="font-[family-name:var(--font-display)] text-3xl text-[var(--brand-dark)]">
          KI-Compliance-Wizard
        </h1>
        <p className="mt-1 text-slate-600">
          Schritt {step + 1} von {WIZARD_STEPS.length}: {WIZARD_STEPS[step].title}
        </p>
        <div className="mt-4 h-2 overflow-hidden rounded-full bg-[#d9e6f2]">
          <div className="h-full bg-[var(--brand)] transition-all" style={{ width: `${progress}%` }} />
        </div>
      </header>

      <Card>
        <CardHeader>
          <CardTitle>{WIZARD_STEPS[step].title}</CardTitle>
          <CardDescription>{WIZARD_STEPS[step].intro}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {step === 0 && (
            <>
              <CheckboxField
                id="machine"
                label="Ist das System maschinengestützt und operiert es mit einer gewissen Autonomie?"
                checked={assessment.ai_is_machine_based}
                onCheckedChange={(v) => patch("ai_is_machine_based", v)}
              />
              <CheckboxField
                id="infer"
                label="Leitet das System aus Eingabedaten Schlussfolgerungen ab (z. B. Texte, Vorhersagen, Vorschläge)?"
                checked={assessment.ai_is_inferencing}
                onCheckedChange={(v) => patch("ai_is_inferencing", v)}
              />
              <CheckboxField
                id="exempt"
                label="Wird das System ausschließlich für Forschung, Militär oder nationale Sicherheit genutzt?"
                checked={assessment.ai_exemption_research_or_military}
                onCheckedChange={(v) => patch("ai_exemption_research_or_military", v)}
              />
            </>
          )}

          {step === 1 && (
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="name">Name des KI-Systems *</Label>
                <Input
                  id="name"
                  value={assessment.projektname}
                  onChange={(e) => patch("projektname", e.target.value)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="fb">Zuständiger Fachbereich</Label>
                <Input
                  id="fb"
                  value={assessment.fachbereich}
                  onChange={(e) => patch("fachbereich", e.target.value)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="zweck">Geschäftszweck</Label>
                <Textarea
                  id="zweck"
                  value={assessment.zweck}
                  onChange={(e) => patch("zweck", e.target.value)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="func">Technische Funktionsweise</Label>
                <Textarea
                  id="func"
                  value={assessment.funktionsweise}
                  onChange={(e) => patch("funktionsweise", e.target.value)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="use">Nutzungsart</Label>
                <Textarea
                  id="use"
                  value={assessment.nutzungsart}
                  onChange={(e) => patch("nutzungsart", e.target.value)}
                />
              </div>
              <CheckboxField
                id="betreiber"
                label="Soll das KI-System in der Rolle als Betreiber (Art. 3) genutzt werden?"
                checked={assessment.ai_role_betreiber}
                onCheckedChange={(v) => patch("ai_role_betreiber", v)}
                hint="Nur die Betreiber-Rolle ist bei der Stadt Osnabrück vorgesehen."
              />
            </div>
          )}

          {step === 2 && (
            <>
              <CheckboxField
                id="sub"
                label="1. Beeinflusst das System direkt oder unterschwellig beteiligte Personen in schadhafter Weise?"
                checked={assessment.ai_subliminal_harmful}
                onCheckedChange={(v) => patch("ai_subliminal_harmful", v)}
              />
              <CheckboxField
                id="vuln"
                label="2. Adressiert das System Alter oder Behinderung in schadhafter Weise?"
                checked={assessment.ai_exploits_vulnerability}
                onCheckedChange={(v) => patch("ai_exploits_vulnerability", v)}
              />
              <CheckboxField
                id="score"
                label="3. Bewertet das System die Vertrauenswürdigkeit einer Person (Social Scoring)?"
                checked={assessment.ai_social_scoring}
                onCheckedChange={(v) => patch("ai_social_scoring", v)}
              />
              <CheckboxField
                id="bio"
                label="4. Verwendet das System biometrische Daten zur Identifizierung von Personen?"
                checked={assessment.ai_biometric_identification}
                onCheckedChange={(v) => patch("ai_biometric_identification", v)}
              />
            </>
          )}

          {step === 3 && (
            <div className="space-y-4">
              <CheckboxField
                id="sec"
                label="1. Sicherheitskomponente / Produkt unter EU-Harmonisierungsvorschriften?"
                checked={assessment.ai_sicherheitskomponente}
                onCheckedChange={(v) => patch("ai_sicherheitskomponente", v)}
              />
              <CheckboxField
                id="conf"
                label="2. Externe Konformitätsbewertung erforderlich?"
                checked={assessment.ai_konformitaetsbewertung}
                onCheckedChange={(v) => patch("ai_konformitaetsbewertung", v)}
              />
              <p className="pt-2 text-sm font-semibold text-[var(--brand)]">Anhang III Bereiche</p>
              <div className="grid gap-2 md:grid-cols-2">
                {(
                  [
                    ["ai_area_biometry", "a. Biometrische Identifizierung"],
                    ["ai_area_critical", "b. Kritische Infrastrukturen"],
                    ["ai_area_education", "c. Bildung"],
                    ["ai_area_employment", "d. Beschäftigung / Personal"],
                    ["ai_area_public_services", "e. Öffentliche / private Grunddienste"],
                    ["ai_area_law_enforcement", "f. Strafverfolgung"],
                    ["ai_area_migration", "g. Migration / Asyl / Grenze"],
                    ["ai_area_justice", "h. Rechtspflege / Demokratie"],
                  ] as const
                ).map(([key, label]) => (
                  <CheckboxField
                    key={key}
                    id={key}
                    label={label}
                    checked={assessment[key]}
                    onCheckedChange={(v) => patch(key, v)}
                  />
                ))}
              </div>
              <CheckboxField
                id="eudb"
                label="4. In der EU-Datenbank für Hochrisiko-KI-Systeme gelistet?"
                checked={assessment.ai_eu_datenbank_gelistet}
                onCheckedChange={(v) => patch("ai_eu_datenbank_gelistet", v)}
                hint="Die EU-Datenbank (Art. 71) befindet sich noch im Aufbau."
              />
              <CheckboxField
                id="narrow"
                label="Nur eng begrenzte Hilfsaufgabe ohne eigene Entscheidungsrelevanz (Art. 6 Abs. 3)?"
                checked={assessment.ai_is_narrow_auxiliary_task}
                onCheckedChange={(v) => patch("ai_is_narrow_auxiliary_task", v)}
              />
            </div>
          )}

          {step === 4 && (
            <div className="space-y-4">
              <CheckboxField
                id="interact"
                label="Interaktion mit natürlichen Personen (z. B. Chatbot)?"
                checked={assessment.ai_nutzer_interaktion}
                onCheckedChange={(v) => patch("ai_nutzer_interaktion", v)}
              />
              <CheckboxField
                id="emotion"
                label="Emotionserkennung oder biometrische Kategorisierung?"
                checked={assessment.ai_emotionserkennung_kategorisierung}
                onCheckedChange={(v) => patch("ai_emotionserkennung_kategorisierung", v)}
              />
              <CheckboxField
                id="deepfake"
                label="Erzeugung/Manipulation von Bild-, Ton- oder Videoinhalten (Deepfakes)?"
                checked={assessment.ai_deepfake}
                onCheckedChange={(v) => patch("ai_deepfake", v)}
              />
              <CheckboxField
                id="texte"
                label="Texte zu Angelegenheiten von öffentlichem Interesse?"
                checked={assessment.ai_texte_oeffentliches_interesse}
                onCheckedChange={(v) => patch("ai_texte_oeffentliches_interesse", v)}
              />
              {assessment.ai_texte_oeffentliches_interesse && (
                <CheckboxField
                  id="redaktion"
                  label="Umfassende menschliche Redaktionshoheit / redaktionelle Verantwortung?"
                  checked={assessment.ai_menschliche_redaktionshoheit}
                  onCheckedChange={(v) => patch("ai_menschliche_redaktionshoheit", v)}
                />
              )}
              <CheckboxField
                id="gpai"
                label="Basiert auf einem allgemeinen KI-Modell (GPAI)?"
                checked={assessment.ai_gpai}
                onCheckedChange={(v) => patch("ai_gpai", v)}
              />
              {assessment.ai_gpai && (
                <div className="space-y-2">
                  <Label htmlFor="flops">Trainingskapazität (FLOPS)</Label>
                  <Input
                    id="flops"
                    type="number"
                    value={assessment.ai_gpai_flops || ""}
                    onChange={(e) => patch("ai_gpai_flops", Number(e.target.value) || 0)}
                    placeholder="z. B. 1e25"
                  />
                </div>
              )}
            </div>
          )}

          {sources.length > 0 && (
            <p className="pt-2 text-xs text-slate-500">
              Rechtsquellen:{" "}
              {sources.map((s, i) => (
                <span key={s.url}>
                  {i > 0 ? " · " : null}
                  <a href={s.url} target="_blank" rel="noreferrer" className="text-[var(--brand)] underline">
                    {s.label}
                  </a>
                </span>
              ))}
            </p>
          )}

          {error && <p className="rounded-lg bg-[#eef4fa] p-3 text-sm text-[var(--brand)]">{error}</p>}

          <div className="flex flex-wrap justify-between gap-3 pt-4">
            <Button variant="outline" disabled={step === 0} onClick={() => setStep((s) => s - 1)}>
              <ArrowLeft className="h-4 w-4" /> Zurück
            </Button>
            {step < WIZARD_STEPS.length - 1 ? (
              <Button disabled={!canNext} onClick={() => setStep((s) => s + 1)}>
                Weiter <ArrowRight className="h-4 w-4" />
              </Button>
            ) : (
              <Button disabled={submitting} onClick={classifyAndGo}>
                {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                Bewertung durchführen
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
