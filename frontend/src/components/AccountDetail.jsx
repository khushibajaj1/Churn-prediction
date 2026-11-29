import { useEffect, useState } from "react";
import { api, money, track } from "../api.js";

export default function AccountDetail({ accountId, onChange }) {
  const [acct, setAcct] = useState(null);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [wrong, setWrong] = useState(false);

  useEffect(() => {
    if (!accountId) return;
    setAcct(null);
    setWrong(false);
    api.account(accountId).then(setAcct).catch(() => setAcct(null));
  }, [accountId]);

  if (!accountId) return <section className="detail muted">Select an account to see why it is flagged.</section>;
  if (!acct) return <section className="detail muted" aria-busy="true">Loading…</section>;

  async function log(status) {
    setBusy(true);
    try {
      await api.logOutcome(acct.account_id, status, note);
      setNote("");
      setAcct(await api.account(acct.account_id));
      onChange();
    } finally {
      setBusy(false);
    }
  }
  function flagWrong() {
    track("alert_marked_wrong", acct.account_id);
    setWrong(true);
    setTimeout(onChange, 150);
  }

  const u = acct.usage;
  const change = u.logins_prev_30d ? Math.round(((u.logins_last_30d - u.logins_prev_30d) / u.logins_prev_30d) * 100) : 0;
  const maxPts = Math.max(...acct.breakdown.map((b) => b.points), 1);
  const atRisk = acct.risk_level !== "Low";

  return (
    <section className="detail" aria-label={`Details for ${acct.name}`}>
      <div className="d-head">
        <div>
          <h2>{acct.name}</h2>
          <p className="meta">{acct.plan} · {acct.seats} seats · renews in {acct.days_to_renewal} days · {money(acct.arr)} a year</p>
        </div>
        <div className="big">
          <span className="big-num">{acct.health_score}</span>
          <span className="big-label"><i className={`dot ${acct.risk_level.toLowerCase()}`} />{acct.risk_level} risk</span>
        </div>
      </div>

      <div className="meter" aria-hidden="true"><span className="pin" style={{ left: `${acct.health_score}%` }} /></div>
      <div className="scale" aria-hidden="true"><span style={{ left: "0%" }}>0</span><span style={{ left: "40%" }}>40</span><span style={{ left: "70%" }}>70</span><span style={{ left: "100%" }}>100</span></div>

      <div className="action">
        <span className="eyebrow">Recommended · {acct.urgency}</span>
        <p>{acct.action}</p>
        {atRisk && (wrong
          ? <span className="muted small">Marked as a wrong flag.</span>
          : <button className="link" onClick={flagWrong}>This flag looks wrong</button>)}
      </div>

      <h3>Why this score</h3>
      {acct.breakdown.length === 0 ? <p className="muted">No risk signals. Nothing was deducted.</p> : (
        <ul className="why">
          {acct.breakdown.map((b) => (
            <li key={b.signal}>
              <span>{b.reason}</span>
              <span className="pts">−{b.points}</span>
              <span className="bar"><span style={{ width: `${(b.points / maxPts) * 100}%` }} /></span>
            </li>
          ))}
        </ul>
      )}

      <h3>Usage, last 30 days</h3>
      <dl className="usage">
        <div><dt>Logins</dt><dd>{u.logins_last_30d} <small>{change > 0 ? "+" : ""}{change}%</small></dd></div>
        <div><dt>Key features</dt><dd>{u.key_features_last} <small>was {u.key_features_prev}</small></dd></div>
        <div><dt>Last login</dt><dd>{u.days_since_last_login} <small>days ago</small></dd></div>
      </dl>

      <h3>Support tickets · {acct.tickets.length}</h3>
      <ul className="tickets">
        {acct.tickets.map((t) => (
          <li key={t.ticket_id}>
            <div className="t-top"><strong>{t.subject}</strong><span className="muted small">{t.days_ago}d ago</span></div>
            <p>{t.body}</p>
            <div className="tags">
              <span className={t.sentiment === "negative" ? "neg" : ""}>{t.sentiment}</span>
              <span>{t.topic.replace("_", " ")}</span>
              <span className={["open", "pending"].includes(t.status) ? "neg" : ""}>{t.status}</span>
            </div>
          </li>
        ))}
        {acct.tickets.length === 0 && <li className="muted">No tickets.</li>}
      </ul>

      <h3>Log what happened</h3>
      {acct.outcome && <p className="muted small">Latest: {acct.outcome.status}{acct.outcome.note ? ` · ${acct.outcome.note}` : ""}</p>}
      <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={2}
        placeholder="Optional note, for example: called the admin, fix promised by Friday" />
      <div className="btns">
        <button className="primary" disabled={busy} onClick={() => log("contacted")}>Mark contacted</button>
        <button disabled={busy} onClick={() => log("saved")}>Saved</button>
        <button disabled={busy} onClick={() => log("lost")}>Lost</button>
      </div>
    </section>
  );
}
