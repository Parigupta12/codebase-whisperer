import { useState } from "react";
import CodeViewer from "./CodeViewer";

const HINTS = {
  Verified: "The quote was found in the cited lines.",
  Inferred: "The citation is real, but the quote was not found in it.",
  Unknown: "The citation could not be checked.",
};

export default function ClaimCard({ claim, defaultOpen }) {
  const [open, setOpen] = useState(!!defaultOpen);
  const [copied, setCopied] = useState(false);
  const m = claim.chunk_id.match(/^(.*):(\d+)-(\d+)$/);
  const start = m ? parseInt(m[2], 10) : 1;

  async function copy() {
    try {
      await navigator.clipboard.writeText(claim.chunk_id);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard not available */
    }
  }

  return (
    <article className={`claim ${claim.label}`}>
      <div className="claim-head">
        <span className={`pill ${claim.label}`} title={HINTS[claim.label]}>
          {claim.label}
        </span>
        <p className="claim-text">{claim.text}</p>
      </div>
      <div className="claim-foot">
        <code className="cite">{claim.chunk_id}</code>
        <div className="actions">
          {claim.code && (
            <button className="link" onClick={() => setOpen((o) => !o)}>
              {open ? "Hide code" : "Show code"}
            </button>
          )}
          <button className="link" onClick={copy}>
            {copied ? "Copied" : "Copy citation"}
          </button>
        </div>
      </div>
      {!claim.code && <div className="muted small">{claim.reason}</div>}
      {open && claim.code && (
        <CodeViewer code={claim.code} startLine={start} quote={claim.quote} />
      )}
    </article>
  );
}