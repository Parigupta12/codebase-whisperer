import { useEffect, useRef, useState } from "react";
import { askQuestion } from "./api";
import RepoPanel from "./components/RepoPanel";
import AnswerView from "./components/AnswerView";
import "./App.css";

const EXAMPLES = [
  { q: "How does Schema.validate work?", tag: "function" },
  { q: "How do I turn an object into a JSON string?", tag: "plain language" },
  { q: "What does the pre_load decorator do?", tag: "decorator" },
  { q: "What does the Schema.to_sql method do?", tag: "should say Unknown" },
];

function Skeleton() {
  return (
    <div className="skeleton-wrap">
      <div className="skeleton" />
      <div className="skeleton short" />
    </div>
  );
}

export default function App() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState([]);
  const [loading, setLoading] = useState(false);
  const [dark, setDark] = useState(() => {
    try {
      const saved = localStorage.getItem("theme");
      if (saved) return saved === "dark";
    } catch {
      /* storage not available */
    }
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  });
  const endRef = useRef(null);

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    try {
      localStorage.setItem("theme", dark ? "dark" : "light");
    } catch {
      /* storage not available */
    }
  }, [dark]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [turns]);

  async function ask(q) {
    const text = (q ?? question).trim();
    if (text.length < 3 || loading) return;
    setLoading(true);
    setQuestion("");
    const id = Date.now();
    setTurns((t) => [...t, { id, question: text, pending: true }]);
    try {
      const result = await askQuestion(text);
      setTurns((t) => t.map((x) => (x.id === id ? { ...x, pending: false, result } : x)));
    } catch (err) {
      const msg =
        err.message === "Failed to fetch"
          ? "Cannot reach the server. Is the backend running?"
          : err.message;
      setTurns((t) => t.map((x) => (x.id === id ? { ...x, pending: false, error: msg } : x)));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">⌘</span>
          Codebase Whisperer
          <span className="tagline">answers you can verify</span>
        </div>
        <button className="btn" onClick={() => setDark((d) => !d)}>
          {dark ? "Light mode" : "Dark mode"}
        </button>
      </header>

      <div className="layout">
        <RepoPanel />

        <main className="main">
          {turns.length === 0 && (
            <section className="hero">
              <h1>Ask anything about the code.</h1>
              <p className="muted">
                Every claim cites a file, a line range and an exact quote, and a verifier checks
                it against the real source. If the code doesn't say, you get "Unknown".
              </p>
              <div className="chips">
                {EXAMPLES.map((e) => (
                  <button key={e.q} className="chip" onClick={() => ask(e.q)}>
                    {e.q}
                    <span className="chip-tag">{e.tag}</span>
                  </button>
                ))}
              </div>
            </section>
          )}

          {turns.map((t) => (
            <section key={t.id} className="turn">
              <div className="turn-q">{t.question}</div>
              {t.pending && <Skeleton />}
              {t.error && <div className="notice error">{t.error}</div>}
              {t.result && <AnswerView result={t.result} />}
            </section>
          ))}
          <div ref={endRef} />

          <form
            className="composer"
            onSubmit={(e) => {
              e.preventDefault();
              ask();
            }}
          >
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask about the marshmallow repository..."
              maxLength={300}
            />
            <button className="btn primary" disabled={loading || question.trim().length < 3}>
              {loading ? "Thinking..." : "Ask"}
            </button>
          </form>
        </main>
      </div>
    </div>
  );
}