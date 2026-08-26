import type { AIActResult, AssessmentInput, AssessmentSummary } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail
        ? typeof body.detail === "string"
          ? body.detail
          : JSON.stringify(body.detail)
        : detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/pdf")) {
    return (await res.blob()) as T;
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  legalSources: () =>
    request<{
      explorer_url: string;
      regulation_label: string;
      wizard_step_sources: Record<string, { label: string; url: string }[]>;
      classification_sources: Record<string, { label: string; url: string }[]>;
      core_articles: { label: string; url: string }[];
    }>("/api/meta/legal-sources"),
  classify: (assessment: AssessmentInput) =>
    request<{ result: AIActResult }>("/api/classify", {
      method: "POST",
      body: JSON.stringify({ assessment }),
    }),
  listAssessments: () => request<AssessmentSummary[]>("/api/assessments"),
  getAssessment: (id: number) =>
    request<{
      id: number;
      assessment: AssessmentInput;
      ai_act_result: AIActResult;
    }>(`/api/assessments/${id}`),
  saveAssessment: (assessment: AssessmentInput, ai_act_result: AIActResult) =>
    request<{ id: number; message: string }>("/api/assessments", {
      method: "POST",
      body: JSON.stringify({ assessment, ai_act_result }),
    }),
  deleteAssessment: (id: number) =>
    request<{ message: string }>(`/api/assessments/${id}`, { method: "DELETE" }),
  downloadPdf: async (assessment: AssessmentInput, ai_act_result: AIActResult) => {
    const blob = await request<Blob>("/api/assessments/pdf", {
      method: "POST",
      body: JSON.stringify({ assessment, ai_act_result }),
    });
    return blob;
  },
  downloadPdfById: async (id: number) => {
    const res = await fetch(`${API_BASE}/api/assessments/${id}/pdf`);
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || res.statusText);
    }
    return res.blob();
  },
};
