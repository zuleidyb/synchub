function formatTime(iso) {
  return new Date(iso + "Z").toLocaleTimeString();
}

export default function JobList({ jobs, onSelectJob }) {
  return (
    <div className="panel">
      <h2>Job Runs</h2>
      {jobs.length === 0 ? (
        <div className="empty-state">No sync jobs yet - click "Trigger Sync" to run one.</div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Job ID</th>
              <th>Started</th>
              <th>Status</th>
              <th>Total</th>
              <th>Success</th>
              <th>Failed</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.id} className="clickable" onClick={() => onSelectJob(job.id)}>
                <td>#{job.id}</td>
                <td>{formatTime(job.started_at)}</td>
                <td>
                  <span className={`badge ${job.status}`}>{job.status}</span>
                </td>
                <td>{job.total_records}</td>
                <td style={{ color: "var(--success)" }}>{job.success_count}</td>
                <td style={{ color: job.failed_count > 0 ? "var(--failed)" : "var(--muted)" }}>
                  {job.failed_count}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
