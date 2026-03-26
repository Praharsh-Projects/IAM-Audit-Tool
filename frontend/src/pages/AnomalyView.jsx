import { useEffect, useState } from "react";

export default function AnomalyView({ client }) {
  const [data, setData] = useState(null);
  const [message, setMessage] = useState("");

  const load = async () => {
    try {
      const result = await client.get("/anomalies");
      setData(result);
      setMessage("");
    } catch {
      setMessage("Failed to load anomalies");
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (!data) return <section className="panel"><h2>Anomalies</h2><p>{message || "Loading..."}</p></section>;

  return (
    <section className="panel">
      <h2>Anomaly Flags</h2>
      <button onClick={load}>Refresh</button>

      <h3>Orphaned Accounts</h3>
      <ul>{data.orphaned_accounts.map((item) => <li key={item.user_id}>{item.username}</li>)}</ul>

      <h3>Roles Without Users</h3>
      <ul>{data.roles_without_users.map((item) => <li key={item.role_id}>{item.role}</li>)}</ul>

      <h3>Over-Privileged Accounts</h3>
      <ul>{data.over_privileged_accounts.map((item) => <li key={item.user_id}>{item.username} ({item.resource_count})</li>)}</ul>

      <h3>Stale Access</h3>
      <ul>{data.stale_access.map((item) => <li key={item.user_id}>{item.username}</li>)}</ul>
    </section>
  );
}
