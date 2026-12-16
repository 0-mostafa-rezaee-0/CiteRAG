"use client";

import { useEffect, useState } from "react";
import { getEvalResults, type EvalResult } from "@/lib/api";

const METRICS: [key: string, label: string][] = [
  ["overall_accuracy", "Overall accuracy"],
  ["answer_accuracy", "Answer accuracy"],
  ["refusal_accuracy", "Refusal accuracy"],
  ["false_premise_accuracy", "False-premise handling"],
  ["false_refusal_rate", "False refusal rate"],
  ["retrieval_hit_at_k", "Retrieval hit@k"],
  ["citation_precision", "Citation precision"],
];

const pct = (v: number | null | undefined) => (v == null ? "n/a" : `${Math.round(v * 100)}%`);

export default function EvalPage() {
  const [result, setResult] = useState<EvalResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getEvalResults().then(setResult).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error">{error}</p>;
  if (!result) return <p className="muted">Loading evaluation results...</p>;

  return (
    <section>
      <h1>Evaluation dashboard</h1>
      <p className="muted">
        {result.summary.n_questions} questions · provider {result.config.provider} · top_k{" "}
        {result.config.top_k} · min coverage {result.config.min_coverage} · run {result.run_at}
      </p>

      <div className="cards">
        {METRICS.map(([key, label]) => (
          <div key={key} className="card">
            <div className="value">{pct(result.summary[key])}</div>
            <div className="muted small">{label}</div>
          </div>
        ))}
      </div>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Category</th>
            <th>Question</th>
            <th>Outcome</th>
            <th>Coverage</th>
          </tr>
        </thead>
        <tbody>
          {result.rows.map((r) => (
            <tr key={r.id} className={r.correct ? "" : "miss"}>
              <td>{r.id}</td>
              <td>{r.category}</td>
              <td title={r.answer}>{r.question}</td>
              <td>{r.correct ? "✓ " : "✗ "}{r.status}</td>
              <td>{pct(r.coverage)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
