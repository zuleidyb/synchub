import { useEffect, useState, useCallback } from "react";
import { api } from "./api";
import ReconciliationPanel from "./components/ReconciliationPanel";
import JobList from "./components/JobList";
import JobDetail from "./components/JobDetail";

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [reconciliation, setReconciliation] = useState(null);
  const [selectedJob, setSelectedJob] = useState(null);
  const [triggering, setTriggering] = useState(false);
  const [error, setError] = useState(null);

  const refreshAll = useCallback(async () => {
    try {
      const [jobList, recon] = await Promise.all([api.listJobs(), api.getReconciliation()]);
      setJobs(jobList);
      setReconciliation(recon);
      setError(null);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  async function handleTriggerSync() {
    setTriggering(true);
    try {
      await api.triggerSync();
      await refreshAll();
    } catch (e) {
      setError(e.message);
    } finally {
      setTriggering(false);
    }
  }

  async function handleResetDemo() {
    try {
      await api.resetDemo();
      setSelectedJob(null);
      await refreshAll();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleSelectJob(jobId) {
    try {
      const job = await api.getJob(jobId);
      setSelectedJob(job);
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleRetried(jobId) {
    const job = await api.retryJob(jobId);
    setSelectedJob(job);
    await refreshAll();
  }

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>SyncHub</h1>
          <p>Integration monitoring: TalentCRM -&gt; WorkforceERP</p>
        </div>
        <div className="actions">
          <button className="secondary" onClick={handleResetDemo}>
            Reset Demo Data
          </button>
          <button onClick={handleTriggerSync} disabled={triggering}>
            {triggering ? "Syncing..." : "Trigger Sync"}
          </button>
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <ReconciliationPanel reconciliation={reconciliation} />
      <JobList jobs={jobs} onSelectJob={handleSelectJob} />

      {selectedJob && (
        <JobDetail job={selectedJob} onClose={() => setSelectedJob(null)} onRetried={handleRetried} />
      )}
    </div>
  );
}
