import { useState } from "react";
import { api } from "../api";

function FixForm({ record, onFixed }) {
  const [email, setEmail] = useState("");
  const [dept, setDept] = useState("");
  const [saving, setSaving] = useState(false);

  async function handleSave() {
    setSaving(true);
    try {
      await api.fixSourceRecord(record.source_record_id, {
        email_address: email || undefined,
        department_code: dept || undefined,
      });
      onFixed();
    } finally {
      setSaving(false);
    }
  }

  const suggestsEmail = record.failure_reason?.includes("email");
  const suggestsDept = record.failure_reason?.includes("department code");

  if (!suggestsEmail && !suggestsDept) return null;

  return (
    <div className="fix-form">
      {suggestsEmail && (
        <input
          placeholder="Corrected email address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      )}
      {suggestsDept && (
        <input
          placeholder="Corrected department code (e.g. ENG)"
          value={dept}
          onChange={(e) => setDept(e.target.value)}
        />
      )}
      <button className="secondary" onClick={handleSave} disabled={saving}>
        {saving ? "Saving..." : "Save Fix"}
      </button>
    </div>
  );
}

export default function JobDetail({ job, onClose, onRetried }) {
  const [retrying, setRetrying] = useState(false);

  async function handleRetry() {
    setRetrying(true);
    try {
      await onRetried(job.id);
    } finally {
      setRetrying(false);
    }
  }

  return (
    <div className="overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>
            Job #{job.id} <span className={`badge ${job.status}`}>{job.status}</span>
          </h3>
          <button className="close-btn" onClick={onClose}>
            X
          </button>
        </div>

        {job.failed_count > 0 && (
          <div style={{ marginBottom: 16 }}>
            <button onClick={handleRetry} disabled={retrying}>
              {retrying ? "Retrying..." : `Retry ${job.failed_count} Failed Record(s)`}
            </button>
          </div>
        )}

        {job.records.map((record) => (
          <div className="record-row" key={record.id}>
            <div className="row-top">
              <span>{record.source_record_id}</span>
              <span>
                <span className={`badge ${record.status}`}>{record.status}</span>{" "}
                {record.attempt_count > 1 && (
                  <span style={{ color: "var(--muted)", fontSize: 11 }}>
                    ({record.attempt_count} attempts)
                  </span>
                )}
              </span>
            </div>
            {record.failure_reason && <div className="reason">{record.failure_reason}</div>}
            {record.status === "FAILED" && (
              <FixForm record={record} onFixed={() => onRetried(job.id)} />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
