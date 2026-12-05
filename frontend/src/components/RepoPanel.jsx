export default function RepoPanel() {
  return (
    <aside className="panel">
      <div className="card">
        <div className="panel-title">Repository</div>
        <div className="repo active">
          <div className="repo-name">marshmallow-code/marshmallow</div>
          <div className="muted small">Python · demo repository · 1,129 code chunks</div>
        </div>
      </div>

      <div className="card">
        <div className="panel-title">Import from GitHub</div>
        <input className="repo-input" disabled placeholder="https://github.com/owner/repo" />
        <button className="btn" disabled>
          Import (coming soon)
        </button>
      </div>

      <div className="card">
        <div className="panel-title">What the labels mean</div>
        <div className="legend">
          <span className="pill Verified">Verified</span>
          <span className="small">The quote was found in the cited lines.</span>
          <span className="pill Inferred">Inferred</span>
          <span className="small">Real citation, but the quote was not found.</span>
          <span className="pill Unknown">Unknown</span>
          <span className="small">The citation could not be checked.</span>
        </div>
      </div>
    </aside>
  );
}