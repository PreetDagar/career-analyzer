import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api.js";
import ResultView from "../components/ResultView.jsx";

export default function AnalysisDetail() {
  const { id } = useParams();
  const [a, setA] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.getAnalysis(id).then(setA).catch((e) => setError(e.message));
  }, [id]);

  return (
    <>
      <p><Link to="/">Back to dashboard</Link></p>
      {error && <p className="error">{error}</p>}
      {!a && !error && <p className="muted">Loading…</p>}
      {a && <ResultView a={a} />}
    </>
  );
}
