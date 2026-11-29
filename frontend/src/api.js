async function request(path, options) {
  const res = await fetch(path, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try { detail = (await res.json()).detail || detail; } catch { /* keep default */ }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  config: () => request("/api/config"),
  summary: () => request("/api/summary"),
  accounts: (level = "All") => request(`/api/accounts?level=${level}`),
  account: (id) => request(`/api/accounts/${id}`),
  insights: () => request("/api/insights"),
  logOutcome: (id, status, note) =>
    request(`/api/accounts/${id}/outcome`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status, note }),
    }),
  importCsv: (form) => request("/api/upload", { method: "POST", body: form }),
  useSample: () => request("/api/upload", { method: "DELETE" }),
  resetActivity: () => request("/api/outcomes", { method: "DELETE" }),
};

// Fire-and-forget event tracking (see the event tracking sheet in docs/PRD.md).
export function track(event, accountId = null, props = {}) {
  fetch("/api/events", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ event, account_id: accountId, props }),
  }).catch(() => {});
}

export function money(n) {
  if (n >= 1e7) return `₹${(n / 1e7).toFixed(2)} Cr`;
  if (n >= 1e5) return `₹${(n / 1e5).toFixed(1)} L`;
  return `₹${Math.round(n).toLocaleString("en-IN")}`;
}
