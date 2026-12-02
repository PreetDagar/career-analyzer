import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

export default function CareerPaths() {
  const [resumes, setResumes] = useState(null);
  const [resumeId, setResumeId] = useState("");
  const [roles, setRoles] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.listResumes().then((r) => { setResumes(r); if (r[0]) setResumeId(String(r[0].id)); }).catch((e) => setError(e.message));
  }, []);

  async function run() {
    setError("");
    setBusy(true);
    try {
      setRoles(await api.careerPaths({ resume_id: Number(resumeId), top_n: 5 }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (resumes && resumes.length === 0)
    return (<><h1>Career paths</h1><p className="muted">Upload a resume first. <Link to="/resumes">Go to resumes</Link></p></>);

  return (
    <>
      <h1>Career paths</h1>
      <section className="card upload">
        <label className="grow">
          Resume
          <select value={resumeId} onChange={(e) => setResumeId(e.target.value)}>
            {(resumes || []).map((r) => <option key={r.id} value={r.id}>{r.filename}</option>)}
          </select>
        </label>
        <button className="btn" disabled={busy || !resumeId} onClick={run}>{busy ? "Ranking roles…" : "Find best-fit roles"}</button>
      </section>
      {error && <p className="error" role="alert">{error}</p>}
      {roles?.map((r) => (
        <section className="card" key={r.role}>
          <div className="row-between">
            <h3>{r.role}</h3>
            <strong className="big">{Math.round(r.score)}</strong>
          </div>
          <div className="bar" aria-hidden="true"><i style={{ width: `${r.score}%` }} /></div>
          <p className="muted">{r.description}</p>
          <div className="chips">
            {r.matched_skills.map((s) => <span key={s} className="mark hit">{s}</span>)}
            {r.missing_skills.map((s) => <span key={s} className="mark gap">{s}</span>)}
          </div>
        </section>
      ))}
    </>
  );
}
