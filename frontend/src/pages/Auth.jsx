import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext.jsx";

export default function Auth({ mode }) {
  const isRegister = mode === "register";
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (isRegister) await register(form.name, form.email, form.password);
      else await login(form.email, form.password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth">
      <div className="auth-intro">
        <h1>See your resume the way a hiring filter does.</h1>
        <p>
          Upload a PDF, paste a job description, and find out which skills match, which are missing, and what to rewrite.
        </p>
        <p className="specimen">
          <span className="mark hit">Python</span> <span className="mark hit">FastAPI</span>{" "}
          <span className="mark gap">Kubernetes</span> <span className="mark hit">PostgreSQL</span>{" "}
          <span className="mark gap">Terraform</span>
        </p>
      </div>
      <form className="card auth-form" onSubmit={submit}>
        <h2>{isRegister ? "Create your account" : "Log in"}</h2>
        {isRegister && (
          <label>Full name<input required value={form.name} onChange={set("name")} autoComplete="name" /></label>
        )}
        <label>Email<input type="email" required value={form.email} onChange={set("email")} autoComplete="email" /></label>
        <label>
          Password
          <input
            type="password"
            required
            minLength={isRegister ? 8 : 1}
            value={form.password}
            onChange={set("password")}
            autoComplete={isRegister ? "new-password" : "current-password"}
          />
          {isRegister && <small className="muted">At least 8 characters.</small>}
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" disabled={busy}>{busy ? "Please wait…" : isRegister ? "Create account" : "Log in"}</button>
        <p className="muted">
          {isRegister ? "Already registered? " : "New here? "}
          <Link to={isRegister ? "/login" : "/register"}>{isRegister ? "Log in" : "Create an account"}</Link>
        </p>
      </form>
    </div>
  );
}
