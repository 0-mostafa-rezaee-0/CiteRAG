// Typed client for the CiteRAG FastAPI backend.

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Citation = {
  number: number;
  chunk_id: string;
  doc_id: string;
  title: string;
  section: string;
  snippet: string;
};

export type Answer = {
  question: string;
  status: "answered" | "refused" | "false_premise";
  answer: string;
  citations: Citation[];
  coverage: number;
  missing_terms: string[];
  provider: string;
  latency_ms: number;
  refusal_reason: string;
};

export type EvalRow = {
  id: string;
  category: "answerable" | "unanswerable" | "false_premise";
  question: string;
  status: string;
  answer: string;
  correct: boolean;
  coverage: number;
};

export type EvalResult = {
  run_at: string;
  config: { provider: string; top_k: number; min_coverage: number };
  summary: Record<string, number | null>;
  rows: EvalRow[];
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store", ...init });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const ask = (question: string) =>
  request<Answer>("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

export const getEvalResults = () => request<EvalResult>("/eval/results");
