import ClaimCard from "./ClaimCard";

export default function AnswerView({ result }) {
  const counts = { Verified: 0, Inferred: 0, Unknown: 0 };
  result.claims.forEach((c) => {
    counts[c.label] = (counts[c.label] || 0) + 1;
  });
  const cited = new Set(result.claims.map((c) => c.chunk_id));

  return (
    <div className="answer">
      {result.unknown && (
        <div className="notice warn">
          <strong>Unknown.</strong> The retrieved code does not contain an answer, so I won't
          guess. Try naming a function or class, or ask about something in this repository.
        </div>
      )}

      {result.claims.length > 0 && (
        <div className="summary">
          {result.claims.length} claim{result.claims.length > 1 ? "s" : ""} · {counts.Verified}{" "}
          verified
          {counts.Inferred > 0 && ` · ${counts.Inferred} inferred`}
          {counts.Unknown > 0 && ` · ${counts.Unknown} unknown`}
        </div>
      )}

      {result.claims.map((c, i) => (
        <ClaimCard key={i} claim={c} defaultOpen={i === 0} />
      ))}

      <details className="drawer">
        <summary>Retrieved code the model was allowed to see ({result.retrieved.length})</summary>
        <ul>
          {result.retrieved.map((r) => (
            <li key={r.id}>
              <code>{r.id}</code>
              <span className="muted">
                {" "}
                {r.kind} {r.name} · score {r.score}
              </span>
              {cited.has(r.id) && <span className="tag">cited</span>}
            </li>
          ))}
        </ul>
      </details>
      <div className="meta">{result.tokens.input + result.tokens.output} tokens used</div>
    </div>
  );
}