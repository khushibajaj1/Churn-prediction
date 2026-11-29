import { useCallback, useEffect, useRef, useState } from "react";
import { api, track } from "./api.js";
import Summary from "./components/Summary.jsx";
import AccountList from "./components/AccountList.jsx";
import AccountDetail from "./components/AccountDetail.jsx";
import Insights from "./components/Insights.jsx";
import ImportPanel from "./components/ImportPanel.jsx";

export default function App() {
  const [summary, setSummary] = useState(null);
  const [accounts, setAccounts] = useState([]);
  const [level, setLevel] = useState("All");
  const [selectedId, setSelectedId] = useState(null);
  const [view, setView] = useState("accounts");
  const [showImport, setShowImport] = useState(false);
  const [error, setError] = useState("");
  const [demo, setDemo] = useState(false);
  const firstLoad = useRef(true);

  const refresh = useCallback(async () => {
    try {
      const [s, a] = await Promise.all([api.summary(), api.accounts(level)]);
      setSummary(s);
      setAccounts(a);
      setError("");
      setSelectedId((cur) => (cur && a.some((x) => x.account_id === cur) ? cur : a[0]?.account_id ?? null));
    } catch {
      setError("Cannot reach the API. Start the backend: uvicorn app.main:app --reload");
    }
  }, [level]);

  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => { track("list_viewed"); }, []);
  useEffect(() => { api.config().then((c) => setDemo(c.demo_mode)).catch(() => {}); }, []);

  function changeLevel(l) {
    setLevel(l);
    track("filter_applied", null, { level: l });
  }
  function selectAccount(id) {
    const rank = accounts.findIndex((a) => a.account_id === id) + 1;
    setSelectedId(id);
    track("account_opened", id, { rank });
  }
  function changeView(v) {
    setView(v);
    if (v === "insights") track("insights_viewed");
  }

  return (
    <div className="app">
      <header className="top">
        <div>
          <h1>RetainAI</h1>
          <p className="tagline">Which customers to call this week, and why.</p>
        </div>
        <nav className="tabs" aria-label="Views">
          <button className={view === "accounts" ? "on" : ""} onClick={() => changeView("accounts")}>Accounts</button>
          <button className={view === "insights" ? "on" : ""} onClick={() => changeView("insights")}>Insights</button>
          <button className={showImport ? "on" : ""} onClick={() => setShowImport((v) => !v)}>Data</button>
        </nav>
      </header>

      {showImport && (
        <ImportPanel demo={demo} source={summary?.source} onDone={() => { setSelectedId(null); refresh(); }} />
      )}
      {error && <div className="error" role="alert">{error}</div>}
      <Summary data={summary} />

      {view === "accounts" ? (
        <main className="split">
          <AccountList accounts={accounts} level={level} onLevel={changeLevel}
            selectedId={selectedId} onSelect={selectAccount} />
          <AccountDetail accountId={selectedId} onChange={refresh} />
        </main>
      ) : (
        <Insights />
      )}
      <footer className="foot">
        {summary?.source === "uploaded" ? "Showing your imported data." : "Showing synthetic sample data."}{" "}
        The health score is rules-based, and every point lost is explained.
      </footer>
    </div>
  );
}
