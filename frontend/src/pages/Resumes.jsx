import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

function grouped(skills) {
  return skills.reduce((acc, s) => ((acc[s.category] ||= []).push(s.name), acc), {});
}

export default function Resumes() {
  const [resumes, setResumes] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const input = useRef();

  const load = () => api.listResumes().then(setResumes).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  async function onFile(e) {
    const file = e.target.files[0];
    e.target.value = "";
    if (!file) return;
    setError("");
    setBusy(true);
    try {
      await api.uploadResume(file);
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function remove(id) {
    if (!confirm("Delete this resume and its analyses?")) return;
    await api.deleteResume(id);
    load();
  }

  return (
    <>
      <h1>Resumes</h1>
      <section className="card upload">
        <div>
          <h2>Upload a PDF resume</h2>
          <p className="muted">Text-based PDFs up to 5 MB. We extract the text and detect technical skills.</p>
        </div>
        <input ref={input} type="file" accept="application/pdf,.pdf" hidden onChange={onFile} />
        <button className="btn" disabled={busy} onClick={() => input.current.click()}>
          {busy ? "Reading PDF…" : "Choose PDF"}
        </button>
      </section>
      {error && <p className="error" role="alert">{error}</p>}

      {resumes?.length === 0 && <p className="muted">No resumes yet. Upload one to see the skills we detect.</p>}
      {resumes?.map((r) => (
        <section className="card" key={r.id}>
          <div className="row-between">
            <div>
              <h3>{r.filename}</h3>
              <p className="muted">{r.page_count} {r.page_count === 1 ? "page" : "pages"}, {r.skills.length} skills detected, uploaded {new Date(r.created_at).toLocaleDateString()}</p>
            </div>
            <div className="actions">
              <Link className="btn small" to={`/analyze?resume=${r.id}`}>Analyze</Link>
              <button className="btn ghost small" onClick={() => remove(r.id)}>Delete</button>
            </div>
          </div>
          {r.skills.length === 0 ? (
            <p className="muted">No known technical skills were found in this resume.</p>
          ) : (
            Object.entries(grouped(r.skills)).map(([cat, names]) => (
              <div className="skill-row" key={cat}>
                <span className="cat">{cat}</span>
                <div className="chips">{names.map((n) => <span key={n} className="mark hit">{n}</span>)}</div>
              </div>
            ))
          )}
        </section>
      ))}
    </>
  );
}
