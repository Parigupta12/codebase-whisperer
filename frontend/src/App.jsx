import { useState } from "react";
import "./App.css";

const API = import.meta.env.DEV ? "http://localhost:8000" : "";
const ICONS = { Verified: "✅", Inferred: "🟡", Unknown: "❌" };

export default function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function ask(e) {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(
          typeof body.detail === "string" ? body.detail : `Server returned ${res.status}`
        );
      }
      setResult(await res.json());
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot reach the server. Is the backend running?"
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <h1>Codebase Whisperer</h1>
      <div className="sub">
        Ask about the marshmallow repository. Every claim is checked against the real code.
      </div>

      <form className="row" onSubmit={ask}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="How does Schema.validate work?"
        />
        <button disabled={loading}>{loading ? "Thinking..." : "Ask"}</button>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <>
          {result.unknown && (
            <div className="banner">
              <b>Unknown.</b> The retrieved code does not contain an answer, so I will not guess.
            </div>
          )}

          {result.claims.map((c, i) => (
            <div key={i} className={`card ${c.label}`}>
              <span className="badge">
                {ICONS[c.label]} {c.label}
              </span>
              {c.text}
              <div className="cite">
                {c.chunk_id} ({c.reason})
              </div>
              {c.code && (
                <details>
                  <summary>Show cited code</summary>
                  <pre>{c.code}</pre>
                </details>
              )}
            </div>
          ))}

          <details className="meta">
            <summary>Retrieved chunks (what the model was allowed to see)</summary>
            <ul>
              {result.retrieved.map((r) => (
                <li key={r.id}>
                  {r.score} {r.id} ({r.kind} {r.name})
                </li>
              ))}
            </ul>
          </details>
          <div className="meta">
            Tokens: {result.tokens.input} in, {result.tokens.output} out
          </div>
        </>
      )}
    </div>
  );
}