import { money } from "../api.js";

export default function Summary({ data }) {
  if (!data) return <section className="summary" aria-busy="true" />;
  const items = [
    { label: "Accounts", value: data.total_accounts, note: `${money(data.total_arr)} a year` },
    { label: "High risk", value: data.high, note: `${money(data.high_risk_arr)} a year` },
    { label: "Revenue at risk", value: money(data.revenue_at_risk), note: "high and medium" },
    { label: "High-risk contacted", value: `${data.high_risk_contacted_pct}%`, note: `${data.saved_count} saved · ${data.lost_count} lost` },
    { label: "Flags marked wrong", value: `${data.false_alert_pct}%`, note: `${data.false_alert_count} of flagged` },
  ];
  return (
    <section className="summary" aria-label="Summary">
      {items.map((i) => (
        <div key={i.label} className="stat">
          <div className="stat-value">{i.value}</div>
          <div className="stat-label">{i.label}</div>
          <div className="stat-note">{i.note}</div>
        </div>
      ))}
    </section>
  );
}
