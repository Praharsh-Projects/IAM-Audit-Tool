import { useMemo, useState } from "react";
import AnomalyView from "./pages/AnomalyView";
import Dashboard from "./pages/Dashboard";
import Registry from "./pages/Registry";
import ReviewWorkflow from "./pages/ReviewWorkflow";

const apiBase = import.meta.env.VITE_API_BASE_URL || "http://localhost:8003";

async function apiRequest(path, method, token, body) {
  const response = await fetch(`${apiBase}${path}`, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    ...(body ? { body: JSON.stringify(body) } : {})
  });

  if (!response.ok) {
    const errorBody = await response.text();
    throw new Error(errorBody || `Request failed (${response.status})`);
  }

  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) return response.json();
  return response.blob();
}

export default function App() {
  const [token, setToken] = useState("");
  const [activePage, setActivePage] = useState("dashboard");
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin123");
  const [error, setError] = useState("");

  const client = useMemo(
    () => ({
      get: (path) => apiRequest(path, "GET", token),
      post: (path, body) => apiRequest(path, "POST", token, body)
    }),
    [token]
  );

  const login = async (event) => {
    event.preventDefault();
    setError("");
    try {
      const data = await apiRequest("/auth/login", "POST", undefined, { username, password });
      setToken(data.access_token);
      setActivePage("dashboard");
    } catch {
      setError("Login failed. Use admin/admin123 or reviewer/review123.");
    }
  };

  if (!token) {
    return (
      <main className="container login-shell">
        <h1>IAM Audit Tool</h1>
        <p>Least-privilege review and governance workspace.</p>
        <form className="login-form" onSubmit={login}>
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Username" />
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
          <button type="submit">Sign in</button>
        </form>
        {error ? <p className="error">{error}</p> : null}
      </main>
    );
  }

  return (
    <main className="container">
      <header>
        <h1>IAM Audit Tool</h1>
        <p>User-role-resource mapping, anomaly flags, and access review workflow.</p>
      </header>

      <nav className="tabs">
        <button onClick={() => setActivePage("dashboard")}>Dashboard</button>
        <button onClick={() => setActivePage("registry")}>Registry</button>
        <button onClick={() => setActivePage("anomalies")}>Anomalies</button>
        <button onClick={() => setActivePage("reviews")}>Reviews</button>
        <button onClick={() => setToken("")}>Sign out</button>
      </nav>

      {activePage === "dashboard" ? <Dashboard client={client} /> : null}
      {activePage === "registry" ? <Registry client={client} /> : null}
      {activePage === "anomalies" ? <AnomalyView client={client} /> : null}
      {activePage === "reviews" ? <ReviewWorkflow client={client} apiBase={apiBase} token={token} /> : null}
    </main>
  );
}
