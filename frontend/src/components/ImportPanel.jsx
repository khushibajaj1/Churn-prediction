import { useState } from "react";
import { api } from "../api.js";

const FILES = [
  ["accounts", "accounts.csv", "account_id, name, plan, seats, mrr, days_to_renewal"],
  ["usage", "usage.csv", "account_id, logins_prev_30d, logins_last_30d, key_features_prev, key_features_last, days_since_last_login"],
  ["tickets", "tickets.csv", "ticket_id, account_id, days_ago, subject, body, status (open, pending, resolved)"],
];

export default function ImportPanel({ demo, source, onDone }) {
  const [msg, setMsg] = useState({ kind: "", text: "" });
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    if (![...form.values()].every((v) => v && v.size > 0)) {
      setMsg({ kind: "error", text: "Choose all three files first." });
      return;
    }
    setBusy(true);
    try {
      const r = await api.importCsv(form);
      setMsg({ kind: "ok", text: `Imported ${r.accounts} accounts.` });
      onDone();
    } catch (err) {
      setMsg({ kind: "error", text: err.message });
    } finally {
      setBusy(false);
    }
  }
  async function sample() {
    setBusy(true);
    try {
      await api.useSample();
      setMsg({ kind: "ok", text: "Back to the sample data." });
      onDone();
    } finally {
      setBusy(false);
    }
  }

  if (demo) {
    return (
      <div className="import">
        <div className="eyebrow">Import your own data</div>
        <p className="muted small">Importing is turned off in this live demo so visitors do not overwrite each other’s data. Run the project locally (see the README) to import your own CSV files.</p>
      </div>
    );
  }

  return (
    <form className="import" onSubmit={submit}>
      <div className="eyebrow">Import your own data</div>
      <p className="muted small">Replaces the current data and clears logged outcomes. Nothing changes if a file has a problem.</p>
      <div className="files">
        {FILES.map(([name, label, cols]) => (
          <label key={name}>
            <span>{label}</span>
            <input type="file" name={name} accept=".csv" />
            <small className="muted">{cols}</small>
          </label>
        ))}
      </div>
      <div className="btns">
        <button className="primary" disabled={busy}>Import</button>
        {source === "uploaded" && <button type="button" disabled={busy} onClick={sample}>Use sample data</button>}
        {msg.text && <span className={msg.kind === "error" ? "msg err" : "msg"} role="status">{msg.text}</span>}
      </div>
    </form>
  );
}
