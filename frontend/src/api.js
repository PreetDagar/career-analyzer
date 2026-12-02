const BASE = import.meta.env.VITE_API_URL || "";
const TOKEN_KEY = "career_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let payload;
  if (form) payload = form;
  else if (body) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(`${BASE}/api${path}`, { method, headers, body: payload });
  } catch {
    throw new Error("Cannot reach the server. Check that the backend is running.");
  }
  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && token) {
      setToken(null);
      window.dispatchEvent(new Event("auth:expired"));
    }
    const detail = data?.detail;
    throw new Error(Array.isArray(detail) ? detail.map((d) => d.msg).join(". ") : detail || "Something went wrong.");
  }
  return data;
}

export const api = {
  register: (body) => request("/auth/register", { method: "POST", body }),
  login: (body) => request("/auth/login", { method: "POST", body }),
  me: () => request("/auth/me"),
  stats: () => request("/stats"),
  listResumes: () => request("/resumes"),
  uploadResume: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/resumes", { method: "POST", form });
  },
  deleteResume: (id) => request(`/resumes/${id}`, { method: "DELETE" }),
  analyze: (body) => request("/analyses", { method: "POST", body }),
  listAnalyses: () => request("/analyses"),
  getAnalysis: (id) => request(`/analyses/${id}`),
  deleteAnalysis: (id) => request(`/analyses/${id}`, { method: "DELETE" }),
  careerPaths: (body) => request("/career-paths", { method: "POST", body }),
};
