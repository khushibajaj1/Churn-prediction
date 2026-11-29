import { money } from "../api.js";

const LEVELS = ["All", "High", "Medium", "Low"];

export default function AccountList({ accounts, level, onLevel, selectedId, onSelect }) {
  return (
    <section className="queue" aria-label="Ranked accounts">
      <div className="queue-head">
        <span className="eyebrow">Ranked by revenue at risk</span>
        <div className="filters" role="group" aria-label="Filter by risk">
          {LEVELS.map((l) => (
            <button key={l} className={level === l ? "on" : ""} onClick={() => onLevel(l)}>{l}</button>
          ))}
        </div>
      </div>
      <ol className="rows">
        {accounts.map((a, i) => (
          <li key={a.account_id}>
            <button className={`row ${selectedId === a.account_id ? "sel" : ""}`} onClick={() => onSelect(a.account_id)}>
              <span className="rank">{i + 1}</span>
              <span className="who">
                <span className="name">{a.name}{a.outcome && <em className="state"> · {a.outcome.status}</em>}</span>
                <span className="why">{a.top_reasons[0] || "No risk signals"}</span>
              </span>
              <span className="num">
                <span className="score"><i className={`dot ${a.risk_level.toLowerCase()}`} />{a.health_score}</span>
                <span className="sub">{money(a.revenue_at_risk)}</span>
              </span>
            </button>
          </li>
        ))}
        {accounts.length === 0 && <li className="empty">No accounts match this filter.</li>}
      </ol>
    </section>
  );
}
