import { useEffect, useState } from "react";
import { Bar } from "react-chartjs-2";
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Legend, Tooltip);

export default function Dashboard({ client }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    client.get("/dashboard").then(setData).catch(() => setData(null));
  }, [client]);

  if (!data) return <section className="panel"><h2>Dashboard</h2><p>Loading dashboard...</p></section>;

  const chartData = {
    labels: ["Users", "Roles", "Orphaned", "Over-Privileged", "Stale"],
    datasets: [
      {
        label: "Current Count",
        data: [
          data.users_total,
          data.roles_total,
          data.orphaned_accounts,
          data.over_privileged_accounts,
          data.stale_access
        ],
        backgroundColor: [
          "rgba(2, 132, 199, 0.8)",
          "rgba(15, 118, 110, 0.8)",
          "rgba(245, 158, 11, 0.8)",
          "rgba(220, 38, 38, 0.8)",
          "rgba(14, 116, 144, 0.8)"
        ]
      }
    ]
  };

  return (
    <section className="panel">
      <h2>Governance Dashboard</h2>
      <Bar data={chartData} />
    </section>
  );
}
