export default function ReconciliationPanel({ reconciliation }) {
  if (!reconciliation) return null;

  const { source_total, target_total, matched, missing_in_target } = reconciliation;

  return (
    <div className="panel">
      <h2>Reconciliation</h2>
      <div className="stat-grid">
        <div className="stat-card">
          <div className="value">{source_total}</div>
          <div className="label">Source Records</div>
        </div>
        <div className="stat-card">
          <div className="value">{target_total}</div>
          <div className="label">Target Records</div>
        </div>
        <div className="stat-card">
          <div className="value">{matched}</div>
          <div className="label">Matched</div>
        </div>
        <div className="stat-card">
          <div className="value" style={{ color: missing_in_target > 0 ? "var(--failed)" : "var(--success)" }}>
            {missing_in_target}
          </div>
          <div className="label">Missing in Target</div>
        </div>
      </div>
    </div>
  );
}
