export const getToken = () => localStorage.getItem("naksha_token");
export async function api<T = any>(path: string, opts: { method?: string; body?: any } = {}): Promise<T> {
  const res = await fetch("/api" + path, {
    method: opts.method || "GET",
    headers: { "Content-Type": "application/json", ...(getToken() ? { Authorization: "Bearer " + getToken() } : {}) },
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  }).catch(() => { throw new Error("Cannot reach the server. Make sure START.bat is running the backend."); });
  if (res.status === 401 && getToken()) { localStorage.removeItem("naksha_token"); window.location.href = "/login"; }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    throw new Error(typeof d === "string" ? d : Array.isArray(d) ? d.map((x: any) => x.msg).join(", ") : "Something went wrong.");
  }
  return data;
}
