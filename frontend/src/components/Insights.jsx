import { useEffect, useState } from "react";
import { api, money } from "../api.js";

export default function Insights() {
  const [rows, setRows] = useState(null);
  useEffect(() => { api.insights().then(setRows).catch(() => setRows([])); }, []);
  if (!rows) return <main className="insights" aria-busy="true" />;
  const max = Math.max(...rows.map((r) => r.arr_affected), 1);
  return (
    <main className="insights">
      <h2>Which complaints sit behind at-risk revenue</h2>
      <p className="muted">Negative tickets from high and medium risk accounts, grouped by topic. Fix the top rows first.</p>
      <table>
        <thead><tr><th>Topic</th><th>Accounts</th><th>Negative tickets</th><th>Yearly revenue affected</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.topic}>
              <td>{r.topic.replace("_", " ")}</td>
              <td className="n">{r.accounts_affected}</td>
              <td className="n">{r.negative_tickets}</td>
              <td className="n"><span className="ibar"><span style={{ width: `${(r.arr_affected / max) * 100}%` }} /></span>{money(r.arr_affected)}</td>
            </tr>
          ))}
          {rows.length === 0 && <tr><td colSpan={4} className="muted">No negative tickets among at-risk accounts.</td></tr>}
        </tbody>
      </table>
    </main>
  );
}
