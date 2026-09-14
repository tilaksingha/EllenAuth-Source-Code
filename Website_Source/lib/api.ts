// RAFF API client — frontend never exposes secret directly for web (proxy via /api/raff)
export const RAFF_API = process.env.NEXT_PUBLIC_RAFF_API || "http://localhost:8000";

export async function raffFetch(path: string, body: any, headers: Record<string,string> = {}) {
  const res = await fetch(`${RAFF_API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...headers },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || data.message || `HTTP ${res.status}`);
  return data;
}

// Web auth (our FastAPI web_auth router)
export const webApi = {
  signup: (data: any) => fetch("/api/web/signup", { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(data) }).then(r=>r.json()),
  signin: (data: any) => fetch("/api/web/signin", { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(data) }).then(r=>r.json()),
  getSecurityQuestions: () => ["What was your first pet's name?", "What city were you born in?", "What is your mother's maiden name?", "What was your childhood nickname?", "What is your favorite book?", "What street did you grow up on?", "What is your favorite movie?", "What was your first car?", "What elementary school did you attend?", "What is your favorite food?", "Who was your childhood hero?", "What is your favorite team?"],
};


// Helper for web dashboard - uses Next.js rewrites (/api/web -> RAFF API) to avoid CORS
export async function webFetch(path: string, opts: RequestInit & { token?: string } = {}) {
  const token = opts.token || (typeof window !== "undefined" ? localStorage.getItem("raff_token") : null);
  const headers: Record<string,string> = { "Content-Type": "application/json", ...(opts.headers as any) };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`/api/web${path}`, { ...opts, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || data.message || `HTTP ${res.status}`);
  return data;
}
