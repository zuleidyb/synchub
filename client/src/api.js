const BASE_URL = "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getSourceRecords: () => request("/api/systems/source"),
  getTargetRecords: () => request("/api/systems/target"),
  getReconciliation: () => request("/api/systems/reconciliation"),
  resetDemo: () => request("/api/systems/source/reset", { method: "POST" }),
  fixSourceRecord: (candidateId, fix) =>
    request(`/api/systems/source/${candidateId}`, {
      method: "PATCH",
      body: JSON.stringify(fix),
    }),

  triggerSync: () => request("/api/jobs/sync", { method: "POST" }),
  listJobs: () => request("/api/jobs"),
  getJob: (jobId) => request(`/api/jobs/${jobId}`),
  retryJob: (jobId) => request(`/api/jobs/${jobId}/retry`, { method: "POST" }),
};