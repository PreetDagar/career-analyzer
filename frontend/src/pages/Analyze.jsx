import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api.js";
import ResultView from "../components/ResultView.jsx";

export default function Analyze() {
  const [params] = useSearchParams();
  const [resumes, setResumes] = useState(null);
  const [resumeId, setResumeId] = useState(params.get("resume") || "");
  const [jobTitle, setJobTitle] = useState("");
  const [jd, setJd] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    api.listResumes().then((r) => {
      setResumes(r);
      if (!resumeId && r[0]) setResumeId(String(r[0].id));
    }).catch((e) => setError(e.message));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setBusy(true);
    try {
      setResult(await api.analyze({ resume_id: Number(resumeId), job_title: jobTitle, job_description: jd }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (resumes && resumes.length === 0)
    return (
      <>
        <h1>New analysis</h1>
        <p className="muted">You need a resume first. <Link to="/resumes">Upload a PDF</Link> to get started.</p>
      </>
    );

  return (
    <>
      <h1>New analysis</h1>
      <form className="card form" onSubmit={submit}>
        <div className="two-col flush">
          <label>
            Resume
            <select value={resumeId} onChange={(e) => setResumeId(e.target.value)} required>
              {(resumes || []).map((r) => <option key={r.id} value={r.id}>{r.filename}</option>)}
            </select>
          </label>
          <label>
            Job title
            <input value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} placeholder="Backend Engineer" required />
          </label>
        </div>
        <label>
          Job description
          <textarea rows={10} value={jd} onChange={(e) => setJd(e.target.value)} minLength={40} required
            placeholder="Paste the full job posting here, including the requirements section." />
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" disabled={busy || !resumeId}>{busy ? "Analyzing…" : "Analyze match"}</button>
      </form>
      {result && <ResultView a={result} />}
    </>
  );
}
