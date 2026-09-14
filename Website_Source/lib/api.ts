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

// --- Origin / API down detection ---
export function isApiDownError(err: any): boolean {
  const msg = String(err?.message || err || "").toLowerCase();
  return (
    msg.includes("failed to fetch") ||
    msg.includes("fetch failed") ||
    msg.includes("networkerror") ||
    msg.includes("network error") ||
    msg.includes("econnrefused") ||
    msg.includes("load failed") ||
    msg.includes("origin error") ||
    msg.includes("521") ||
    msg.includes("522") ||
    msg.includes("523") ||
    msg.includes("502") ||
    msg.includes("503") ||
    msg.includes("504") ||
    msg.includes("api is not") ||
    msg.includes("web server is down")
  );
}

export async function checkApiHealth(signal?: AbortSignal): Promise<boolean> {
  try {
    // Use dedicated health endpoint (proxied to FastAPI /health) — always 200 when process is up, no auth needed
    const res = await fetch(`/api/health`, { method: "GET", headers: {}, signal: signal as any, cache: "no-store" as any } as any).then(r=>r).catch(()=>null);
    // Network failure => down; gateway errors 521/502 etc => down; any other status (200, 401, 404) means process is up
    if (res === null) return false;
    if ([521,522,523,502,503,504].includes(res.status)) return false;
    return true;
  } catch {
    return false;
  }
}


// Helper for web dashboard - uses Next.js rewrites (/api/web -> RAFF API) to avoid CORS
export async function webFetch(path: string, opts: RequestInit & { token?: string } = {}) {
  const token = opts.token || (typeof window !== "undefined" ? localStorage.getItem("raff_token") : null);
  const headers: Record<string,string> = { "Content-Type": "application/json", ...(opts.headers as any) };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let res: Response;
  try {
    res = await fetch(`/api/web${path}`, { ...opts, headers });
  } catch (e: any) {
    // Network failure => API down / Origin error (e.g., API not live, Pterodactyl offline)
    const err: any = new Error(`Web server is down — API not returning connection (origin error 521). ${e?.message || ""}`.trim());
    err.cause = e;
    err.isOriginError = true;
    throw err;
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    // Cloudflare-style origin errors should also be treated as API down
    if ([521,522,523,502,503,504].includes(res.status)) {
      const err: any = new Error(data.detail || data.message || `Web server is down (error ${res.status})`);
      err.status = res.status;
      err.isOriginError = true;
      throw err;
    }
    throw new Error(data.detail || data.message || `HTTP ${res.status}`);
  }
  return data;
}
