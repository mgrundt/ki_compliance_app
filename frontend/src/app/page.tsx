"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ExternalLink, Eye, FileDown, Loader2, Plus, Trash2, Wand2 } from "lucide-react";
import { api } from "@/lib/api";
import type { AssessmentSummary } from "@/lib/types";
import { emptyAssessment } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

function ClassificationBadge({ value }: { value: string | null }) {
  return (
    <span className="inline-flex rounded-md border-l-4 border-[var(--brand)] bg-[var(--brand-muted)] px-2 py-1 text-xs font-semibold text-[var(--brand)]">
      {value || "—"}
    </span>
  );
}

export default function DashboardPage() {
  const [items, setItems] = useState<AssessmentSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      setItems(await api.listAssessments());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Laden fehlgeschlagen");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function startNew() {
    localStorage.removeItem("ki_assessment");
    localStorage.removeItem("ki_result");
    localStorage.setItem("ki_assessment", JSON.stringify(emptyAssessment()));
  }

  async function onDelete(id: number) {
    if (!confirm("Assessment wirklich löschen?")) return;
    setBusyId(id);
    try {
      await api.deleteAssessment(id);
      await load();
    } catch (e) {
      alert(e instanceof Error ? e.message : "Löschen fehlgeschlagen");
    } finally {
      setBusyId(null);
    }
  }

  async function onPdf(id: number) {
    setBusyId(id);
    try {
      const blob = await api.downloadPdfById(id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `KI-Assessment_${id}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      alert(e instanceof Error ? e.message : "PDF-Export fehlgeschlagen");
    } finally {
      setBusyId(null);
    }
  }

  async function onOpen(id: number, edit: boolean) {
    setBusyId(id);
    try {
      const detail = await api.getAssessment(id);
      localStorage.setItem("ki_assessment", JSON.stringify(detail.assessment));
      localStorage.setItem("ki_result", JSON.stringify(detail.ai_act_result));
      window.location.href = edit ? "/wizard" : "/result";
    } catch (e) {
      alert(e instanceof Error ? e.message : "Laden fehlgeschlagen");
      setBusyId(null);
    }
  }

  return (
    <div className="space-y-6">
      <header className="rounded-2xl border border-[#d5e0ea] bg-white/85 p-8 shadow-sm">
        <p className="text-sm font-medium uppercase tracking-[0.14em] text-[var(--brand)]">
          Stadt Osnabrück
        </p>
        <h1 className="mt-2 font-[family-name:var(--font-display)] text-4xl text-[var(--brand-dark)]">
          KI-Compliance Assessment
        </h1>
        <p className="mt-3 max-w-2xl text-slate-600">
          Regelbasierte Einstufung von KI-Systemen nach dem EU AI Act. Interne Governance –
          keine Rechtsberatung.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Button asChild>
            <Link href="/wizard" onClick={startNew}>
              <Plus className="h-4 w-4" />
              Neues Assessment
            </Link>
          </Button>
          <Button variant="outline" asChild>
            <a
              href="https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer"
              target="_blank"
              rel="noreferrer"
            >
              <ExternalLink className="h-4 w-4" />
              EU KI-VO Explorer
            </a>
          </Button>
        </div>
      </header>

      <Card>
        <CardHeader>
          <CardTitle>Bisherige Assessments</CardTitle>
          <CardDescription>Gespeicherte Bewertungen in SQLite</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex items-center gap-2 text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin" /> Laden …
            </div>
          ) : error ? (
            <p className="rounded-lg bg-[#eef4fa] p-4 text-sm text-[var(--brand)]">{error}</p>
          ) : items.length === 0 ? (
            <p className="text-sm text-slate-500">Noch keine Assessments gespeichert.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[640px] text-left text-sm">
                <thead className="border-b border-[#d5e0ea] text-slate-500">
                  <tr>
                    <th className="py-2 pr-3 font-medium">Projekt</th>
                    <th className="py-2 pr-3 font-medium">Fachbereich</th>
                    <th className="py-2 pr-3 font-medium">Einstufung</th>
                    <th className="py-2 pr-3 font-medium">Zeitpunkt</th>
                    <th className="py-2 font-medium">Aktionen</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item) => (
                    <tr key={item.id} className="border-b border-[#eef2f6]">
                      <td className="py-3 pr-3 font-medium text-slate-800">{item.projektname}</td>
                      <td className="py-3 pr-3 text-slate-600">{item.fachbereich || "—"}</td>
                      <td className="py-3 pr-3">
                        <ClassificationBadge value={item.classification} />
                      </td>
                      <td className="py-3 pr-3 text-slate-600">
                        {new Date(item.timestamp).toLocaleString("de-DE")}
                      </td>
                      <td className="py-3">
                        <div className="flex flex-wrap gap-1">
                          <Button
                            size="sm"
                            variant="secondary"
                            disabled={busyId === item.id}
                            onClick={() => onOpen(item.id, false)}
                          >
                            <Eye className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            size="sm"
                            variant="secondary"
                            disabled={busyId === item.id}
                            onClick={() => onOpen(item.id, true)}
                          >
                            <Wand2 className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            size="sm"
                            variant="secondary"
                            disabled={busyId === item.id}
                            onClick={() => onPdf(item.id)}
                          >
                            <FileDown className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            size="sm"
                            variant="destructive"
                            disabled={busyId === item.id}
                            onClick={() => onDelete(item.id)}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
