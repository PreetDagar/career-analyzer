import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

function Trend({ scores }) {
  if (scores.length < 2) return null;
  const w = 320, h = 70, pad = 4;
  const step = (w - pad * 2) / (scores.length - 1);
  const pts = scores.map((s, i) => `${pad + i * step},${h - pad - (s / 100) * (h - pad * 2)}`).join(" ");
  return (
    <svg width="100%" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Recent match scores over time">
      <polyline points={pts} fill="none" stroke="var(--ink)" strokeWidth="2" />
      {scores.map((s, i) => (
        <circle key={i} cx={pad + i * step} cy={h - pad - (s / 100) * (h - pad * 2)} r="3" fill="var(--ink)" />
      ))}
    </svg>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  const load = () =>
    Promise.all([api.stats(), api.listAnalyses()])
      .then(([s, r]) => { setStats(s); setRows(r); })
      .catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  async function remove(id) {
    if (!confirm("Delete this analysis?")) return;
    await api.deleteAnalysis(id);
    load();
  }

  if (error) return <p className="error">{error}</p>;
  if (!stats || !rows) return <p className="muted">Loading…</p>;

  return (
    <>
      <h1>Dashboard</h1>
      <div className="stats">
        <div className="card stat"><span>{stats.analysis_count}</span><p>Analyses run</p></div>
        <div className="card stat"><span>{stats.resume_count}</span><p>Resumes uploaded</p></div>
        <div className="card stat"><span>{stats.average_score ?? "–"}</span><p>Average score</p></div>
        <div className="card stat"><span>{stats.best_score ?? "–"}</span><p>Best score</p></div>
      </div>

      {stats.recent_scores.length > 1 && (
        <section className="card">
          <h3>Your recent scores</h3>
          <Trend scores={stats.recent_scores} />
        </section>
      )}

      <section className="card">
        <div className="row-between">
          <h2>Previous analyses</h2>
          <Link className="btn" to="/analyze">New analysis</Link>
        </div>
        {rows.length === 0 ? (
          <p className="muted">
            Nothing here yet. <Link to="/resumes">Upload a resume</Link>, then run your first analysis against a job posting.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Job</th><th>Resume</th><th>Score</th><th>Gaps</th><th>Date</th><th /></tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.id}>
                    <td><Link to={`/analyses/${r.id}`}>{r.job_title}</Link></td>
                    <td>{r.resume_filename}</td>
                    <td><strong>{Math.round(r.match_score)}</strong></td>
                    <td>{r.missing_count}</td>
                    <td>{new Date(r.created_at).toLocaleDateString()}</td>
                    <td><button className="btn ghost small" onClick={() => remove(r.id)}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
