"use client";

import { useState } from "react";
import { ask, type Answer } from "@/lib/api";

const EXAMPLES = [
  "How much does the Plus plan cost per month?",
  "How do I install the native Linux app?",
  "Does Lumen Notes offer a student discount?",
];

const STATUS_LABEL: Record<Answer["status"], string> = {
  answered: "Answered with citations",
  false_premise: "Corrected a false premise",
  refused: "Not enough evidence",
};

export default function AskPage() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(q: string) {
    if (q.trim().length < 3) return;
    setLoading(true);
    setError("");
    try {
      setAnswer(await ask(q));
    } catch (e) {
      setAnswer(null);
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h1>Ask the Lumen Notes help center</h1>
      <p className="muted">
        Every answer cites its sources. If the documents don&apos;t support an answer, CiteRAG says so.
      </p>

      <form
        className="ask"
        onSubmit={(e) => {
          e.preventDefault();
          submit(question);
        }}
      >
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Type a question..."
          aria-label="Question"
        />
        <button disabled={loading}>{loading ? "Thinking..." : "Ask"}</button>
      </form>

      <div className="examples">
        {EXAMPLES.map((q) => (
          <button
            key={q}
            className="chip"
            onClick={() => {
              setQuestion(q);
              submit(q);
            }}
          >
            {q}
          </button>
        ))}
      </div>

      {error && <p className="error">{error}</p>}

      {answer && (
        <article className={`answer ${answer.status}`}>
          <div className="badge">{STATUS_LABEL[answer.status]}</div>
          <p>{answer.answer}</p>
          <p className="muted small">
            Evidence coverage {(answer.coverage * 100).toFixed(0)}% · provider {answer.provider} ·{" "}
            {answer.latency_ms} ms
            {answer.refusal_reason && ` · ${answer.refusal_reason}`}
          </p>
          {answer.citations.length > 0 && (
            <ol className="sources">
              {answer.citations.map((c) => (
                <li key={c.number} value={c.number}>
                  <strong>
                    {c.title} › {c.section}
                  </strong>
                  <span className="muted small"> ({c.chunk_id})</span>
                  <blockquote>{c.snippet}</blockquote>
                </li>
              ))}
            </ol>
          )}
        </article>
      )}
    </section>
  );
}
