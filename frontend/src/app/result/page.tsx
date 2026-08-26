"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { FileDown, Home, Loader2, Save } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label, Textarea } from "@/components/ui/input";
import { api } from "@/lib/api";
import { AIActResult, AssessmentInput, emptyAssessment } from "@/lib/types";

export default function ResultPage() {
  const [assessment, setAssessment] = useState<AssessmentInput | null>(null);
  const [result, setResult] = useState<AIActResult | null>(null);
  const [sources, setSources] = useState<{ label: string; url: string }[]>([]);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const a = localStorage.getItem("ki_assessment");
    const r = localStorage.getItem("ki_result");
    if (a) setAssessment({ ...emptyAssessment(), ...JSON.parse(a) });
    if (r) setResult(JSON.parse(r));
  }, []);

  useEffect(() => {
    if (!result) return;
    api.legalSources()
      .then((meta) => {
        setSources(meta.classification_sources[result.classification] || []);
      })
      .catch(() => setSources([]));
  }, [result]);

  useEffect(() => {
    if (assessment) localStorage.setItem("ki_assessment", JSON.stringify(assessment));
  }, [assessment]);

  const complete = useMemo(() => {
    if (!assessment) return false;
    return (
      Boolean(assessment.abschliessende_beurteilung.trim()) &&
      Boolean(assessment.abschliessende_massnahmen.trim())
    );
  }, [assessment]);

  if (!assessment || !result) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Kein Assessment vorhanden</CardTitle>
          <CardDescription>Bitte zuerst den Wizard durchlaufen.</CardDescription>
        </CardHeader>
        <CardContent>
          <Button asChild>
            <Link href="/wizard">Zum Wizard</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  async function onSave() {
    if (!assessment || !result) return;
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      const res = await api.saveAssessment(assessment, result);
      setMessage(res.message);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Speichern fehlgeschlagen");
    } finally {
      setBusy(false);
    }
  }

  async function onPdf() {
    if (!assessment || !result) return;
    setBusy(true);
    setError(null);
    try {
      const blob = await api.downloadPdf(assessment, result);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `KI-Assessment_${assessment.projektname.replace(/\s+/g, "_")}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "PDF-Export fehlgeschlagen");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="font-[family-name:var(--font-display)] text-3xl text-[var(--brand-dark)]">
          Bewertungsergebnisse
        </h1>
        <p className="mt-1 text-slate-600">{assessment.projektname}</p>
      </header>

      <div className="rounded-xl border-l-[5px] border-[var(--brand)] bg-[var(--brand-muted)] px-5 py-4">
        <p className="text-sm text-slate-600">AI Act Einstufung</p>
        <p className="text-2xl font-semibold text-[var(--brand-dark)]">{result.classification}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Begründung & Anforderungen</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4 text-sm text-slate-700">
          <p>{result.reasoning}</p>
          <ul className="list-disc space-y-1 pl-5">
            {result.requirements.map((req) => (
              <li key={req}>{req}</li>
            ))}
          </ul>
          {result.transparency_requirements?.length > 0 && (
            <div className="space-y-3 pt-2">
              <p className="font-semibold text-[var(--brand)]">Kennzeichnungsvorgaben</p>
              {result.transparency_requirements.map((t) => (
                <div key={t.category} className="rounded-lg border border-[#d5e0ea] p-3">
                  <p className="font-medium">{t.category}</p>
                  <p className="mt-1">{t.requirement}</p>
                  {t.placement ? <p className="mt-1 text-slate-500">Platzierung: {t.placement}</p> : null}
                  {t.wording_suggestion ? (
                    <p className="mt-1 italic text-slate-500">{t.wording_suggestion}</p>
                  ) : null}
                </div>
              ))}
            </div>
          )}
          {sources.length > 0 && (
            <div>
              <p className="font-semibold text-[var(--brand)]">Rechtsquellen</p>
              <ul className="mt-1 list-disc pl-5">
                {sources.map((s) => (
                  <li key={s.url}>
                    <a href={s.url} target="_blank" rel="noreferrer" className="underline">
                      {s.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Abschließende Beurteilung *</CardTitle>
          <CardDescription>
            Pflichtfelder – Speichern und PDF erst nach vollständiger Angabe.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="beurt">Begründung der abschließenden Beurteilung *</Label>
            <Textarea
              id="beurt"
              value={assessment.abschliessende_beurteilung}
              onChange={(e) =>
                setAssessment({ ...assessment, abschliessende_beurteilung: e.target.value })
              }
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="mass">Geplante bzw. erforderliche Maßnahmen *</Label>
            <Textarea
              id="mass"
              value={assessment.abschliessende_massnahmen}
              onChange={(e) =>
                setAssessment({ ...assessment, abschliessende_massnahmen: e.target.value })
              }
            />
          </div>
          {!complete && (
            <p className="text-sm text-[var(--brand)]">
              Noch ausstehend: Begründung und/oder Maßnahmen.
            </p>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Speichern & Export</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-3">
          <Button disabled={!complete || busy} onClick={onSave}>
            {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
            Speichern
          </Button>
          <Button variant="outline" disabled={!complete || busy} onClick={onPdf}>
            <FileDown className="h-4 w-4" /> PDF herunterladen
          </Button>
          <Button variant="secondary" asChild>
            <Link href="/">
              <Home className="h-4 w-4" /> Dashboard
            </Link>
          </Button>
          {message && <p className="w-full text-sm text-emerald-700">{message}</p>}
          {error && <p className="w-full text-sm text-[var(--brand)]">{error}</p>}
        </CardContent>
      </Card>
    </div>
  );
}
