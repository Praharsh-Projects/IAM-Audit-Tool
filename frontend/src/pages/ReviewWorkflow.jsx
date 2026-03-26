import { useEffect, useState } from "react";

export default function ReviewWorkflow({ client, apiBase, token }) {
  const [users, setUsers] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [logs, setLogs] = useState([]);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({ user_id: "", status: "certify", notes: "" });

  const load = async () => {
    const [u, r, l] = await Promise.all([client.get("/users"), client.get("/reviews"), client.get("/audit-logs")]);
    setUsers(u);
    setReviews(r);
    setLogs(l);
  };

  useEffect(() => {
    load().catch(() => setMessage("Failed to load review workflow"));
  }, []);

  const submit = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      await client.post("/reviews", { user_id: Number(form.user_id), status: form.status, notes: form.notes });
      await load();
      setMessage("Review recorded");
    } catch {
      setMessage("Review failed");
    }
  };

  const downloadReport = async () => {
    const response = await fetch(`${apiBase}/reports/access-review.pdf`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!response.ok) {
      setMessage("Report download failed");
      return;
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "iam_access_review_report.pdf";
    anchor.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <section className="panel">
      <h2>Access Review Workflow</h2>
      <form className="grid-form" onSubmit={submit}>
        <select value={form.user_id} onChange={(e) => setForm({ ...form, user_id: e.target.value })}>
          <option value="">Select user</option>
          {users.map((u) => <option key={u.id} value={u.id}>{u.username}</option>)}
        </select>
        <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
          <option value="certify">certify</option>
          <option value="revoke">revoke</option>
          <option value="flag">flag</option>
        </select>
        <input value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} placeholder="Notes" />
        <button type="submit">Submit review</button>
      </form>
      <button onClick={downloadReport}>Download PDF Report</button>
      {message ? <p>{message}</p> : null}

      <h3>Recent Reviews</h3>
      <ul>{reviews.slice(0, 10).map((r) => <li key={r.id}>User {r.user_id} | {r.status} | {r.reviewer}</li>)}</ul>

      <h3>Audit Log</h3>
      <ul>{logs.slice(0, 10).map((log) => <li key={log.id}>{log.event_type} by {log.actor}</li>)}</ul>
    </section>
  );
}
