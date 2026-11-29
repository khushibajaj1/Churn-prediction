"""RetainAI API.  Run:  uvicorn app.main:app --reload"""
from __future__ import annotations

import csv
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import sentiment
from .scoring import recommend_action, score_account

DATA = Path(__file__).resolve().parent.parent / "data"
UPLOAD_DIR = DATA / "uploaded"
OUTCOMES_FILE = DATA / "outcomes.json"
EVENTS_FILE = DATA / "events.jsonl"
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"  # built React app, if present

# In the public live demo, importing data and resetting are switched off so
# visitors cannot overwrite each other's data. Set DEMO_MODE=true to enable.
DEMO_MODE = os.getenv("DEMO_MODE", "").lower() in ("1", "true", "yes")

REQUIRED = {
    "accounts.csv": ["account_id", "name", "plan", "seats", "mrr", "days_to_renewal"],
    "usage.csv": ["account_id", "logins_prev_30d", "logins_last_30d", "key_features_prev",
                  "key_features_last", "days_since_last_login"],
    "tickets.csv": ["ticket_id", "account_id", "days_ago", "subject", "body", "status"],
}
NUMERIC = {
    "accounts.csv": ["seats", "mrr", "days_to_renewal"],
    "usage.csv": ["logins_prev_30d", "logins_last_30d", "key_features_prev",
                  "key_features_last", "days_since_last_login"],
    "tickets.csv": ["days_ago"],
}
STATUSES = {"open", "pending", "resolved"}
EVENT_NAMES = ("list_viewed", "filter_applied", "account_opened", "insights_viewed", "alert_marked_wrong")

app = FastAPI(title="RetainAI", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class DatasetError(ValueError):
    """Raised with a plain-English message when imported CSV data is not usable."""


def _read_csv(folder: Path, name: str) -> list[dict]:
    path = folder / name
    if not path.exists():
        raise DatasetError(f"{name} is missing.")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED[name] if c not in (reader.fieldnames or [])]
        if missing:
            raise DatasetError(f"{name} is missing column(s): {', '.join(missing)}.")
        rows = list(reader)
    if not rows:
        raise DatasetError(f"{name} has no rows.")
    for n, row in enumerate(rows, start=2):  # row 1 is the header
        for field in NUMERIC.get(name, []):
            try:
                row[field] = int(float(row[field]))
            except (TypeError, ValueError):
                raise DatasetError(f"{name} row {n}: '{field}' must be a number (found '{row[field]}').")
    return rows


def load_dataset(folder: Path) -> dict[str, dict]:
    sentiment._cache.clear()
    accounts = {}
    for a in _read_csv(folder, "accounts.csv"):
        accounts[a["account_id"]] = a
    usage = {}
    for u in _read_csv(folder, "usage.csv"):
        aid = u.pop("account_id")
        usage[aid] = u
    for aid in accounts:
        if aid not in usage:
            raise DatasetError(f"usage.csv has no row for account {aid}.")
    tickets: dict[str, list[dict]] = {aid: [] for aid in accounts}
    for n, t in enumerate(_read_csv(folder, "tickets.csv"), start=2):
        t["status"] = str(t["status"]).strip().lower()
        if t["status"] not in STATUSES:
            raise DatasetError(f"tickets.csv row {n}: status must be open, pending, or resolved (found '{t['status']}').")
        if t["account_id"] not in accounts:
            raise DatasetError(f"tickets.csv row {n}: account '{t['account_id']}' is not in accounts.csv.")
        t.update(sentiment.analyze_ticket(t["ticket_id"], f'{t["subject"]}. {t["body"]}'))
        tickets[t["account_id"]].append(t)

    results = {}
    for aid, acct in accounts.items():
        scored = score_account(acct, usage[aid], tickets[aid])
        scored.update(recommend_action(scored, acct["days_to_renewal"]))
        results[aid] = {
            **acct, **scored,
            "usage": usage[aid],
            "tickets": sorted(tickets[aid], key=lambda t: t["days_ago"]),
        }
    return results


STATE: dict = {"accounts": {}, "source": "sample"}


def _reload() -> None:
    if all((UPLOAD_DIR / n).exists() for n in REQUIRED):
        try:
            STATE["accounts"], STATE["source"] = load_dataset(UPLOAD_DIR), "uploaded"
            return
        except DatasetError:
            pass  # fall back to the sample data
    STATE["accounts"], STATE["source"] = load_dataset(DATA), "sample"


_reload()


# ---------- outcomes and events ----------
def _load_outcomes() -> list[dict]:
    return json.loads(OUTCOMES_FILE.read_text()) if OUTCOMES_FILE.exists() else []


def _latest_outcomes() -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for event in _load_outcomes():
        if event["account_id"] in STATE["accounts"]:
            latest[event["account_id"]] = event
    return latest


def _track(event: str, account_id: str | None = None, props: dict | None = None) -> None:
    line = {"event": event, "account_id": account_id, "props": props or {},
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    with open(EVENTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")


def _events() -> list[dict]:
    if not EVENTS_FILE.exists():
        return []
    return [json.loads(l) for l in EVENTS_FILE.read_text().splitlines() if l.strip()]


def _public(acct: dict, outcome: dict | None, with_detail: bool = False) -> dict:
    keys = ["account_id", "name", "plan", "seats", "mrr", "days_to_renewal", "arr", "health_score",
            "risk_level", "revenue_at_risk", "priority_score", "top_reasons", "action", "urgency",
            "unresolved_count"]
    out = {k: acct[k] for k in keys}
    out["outcome"] = outcome
    if with_detail:
        out["breakdown"] = acct["breakdown"]
        out["usage"] = acct["usage"]
        out["tickets"] = acct["tickets"]
        out["renewal_multiplier"] = acct["renewal_multiplier"]
    return out


# ---------- endpoints ----------
def _block_in_demo() -> None:
    if DEMO_MODE:
        raise HTTPException(403, "This is turned off in the live demo. Run the project locally to use it.")


@app.get("/api/config")
def config():
    return {"demo_mode": DEMO_MODE}


@app.get("/api/health")
def health():
    return {"status": "ok", "accounts_loaded": len(STATE["accounts"]), "source": STATE["source"]}


@app.get("/api/accounts")
def list_accounts(level: Literal["High", "Medium", "Low", "All"] = "All"):
    latest = _latest_outcomes()
    rows = [_public(a, latest.get(aid)) for aid, a in STATE["accounts"].items()]
    if level != "All":
        rows = [r for r in rows if r["risk_level"] == level]
    rows.sort(key=lambda r: r["priority_score"], reverse=True)
    return rows


@app.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    if account_id not in STATE["accounts"]:
        raise HTTPException(404, f"Account {account_id} not found")
    return _public(STATE["accounts"][account_id], _latest_outcomes().get(account_id), with_detail=True)


@app.get("/api/summary")
def summary():
    latest = _latest_outcomes()
    accts = list(STATE["accounts"].values())
    high = [a for a in accts if a["risk_level"] == "High"]
    flagged = {a["account_id"] for a in accts if a["risk_level"] in ("High", "Medium")}
    at_risk = [a for a in accts if a["account_id"] in flagged]
    acted = [a for a in high if a["account_id"] in latest]
    wrong = {e["account_id"] for e in _events() if e["event"] == "alert_marked_wrong"} & flagged
    return {
        "source": STATE["source"],
        "total_accounts": len(accts),
        "high": len(high),
        "medium": sum(1 for a in accts if a["risk_level"] == "Medium"),
        "low": sum(1 for a in accts if a["risk_level"] == "Low"),
        "total_arr": sum(a["arr"] for a in accts),
        "revenue_at_risk": sum(a["revenue_at_risk"] for a in at_risk),
        "high_risk_arr": sum(a["arr"] for a in high),
        "high_risk_contacted_pct": round(len(acted) / len(high) * 100) if high else 0,
        "saved_count": sum(1 for o in latest.values() if o["status"] == "saved"),
        "lost_count": sum(1 for o in latest.values() if o["status"] == "lost"),
        "false_alert_count": len(wrong),
        "false_alert_pct": round(len(wrong) / len(flagged) * 100) if flagged else 0,
    }


class OutcomeIn(BaseModel):
    status: Literal["contacted", "saved", "lost"]
    note: str = ""


@app.post("/api/accounts/{account_id}/outcome")
def log_outcome(account_id: str, body: OutcomeIn):
    if account_id not in STATE["accounts"]:
        raise HTTPException(404, f"Account {account_id} not found")
    events = _load_outcomes()
    event = {
        "account_id": account_id, "status": body.status, "note": body.note.strip(),
        "logged_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    events.append(event)
    OUTCOMES_FILE.write_text(json.dumps(events, indent=2))
    _track("outcome_logged", account_id, {"status": body.status})
    return event


@app.delete("/api/outcomes")
def reset_outcomes():
    """Demo helper: clear logged outcomes and tracked events."""
    _block_in_demo()
    for f in (OUTCOMES_FILE, EVENTS_FILE):
        if f.exists():
            f.unlink()
    return {"cleared": True}


class EventIn(BaseModel):
    event: Literal["list_viewed", "filter_applied", "account_opened", "insights_viewed", "alert_marked_wrong"]
    account_id: str | None = None
    props: dict = {}


@app.post("/api/events")
def track_event(body: EventIn):
    if body.account_id and body.account_id not in STATE["accounts"]:
        raise HTTPException(404, f"Account {body.account_id} not found")
    _track(body.event, body.account_id, body.props)
    return {"tracked": body.event}


@app.get("/api/events")
def event_counts():
    counts: dict[str, int] = {}
    for e in _events():
        counts[e["event"]] = counts.get(e["event"], 0) + 1
    return counts


@app.post("/api/upload")
async def upload(accounts: UploadFile = File(...), usage: UploadFile = File(...), tickets: UploadFile = File(...)):
    """Replace the data with three CSV files. Validates first; nothing changes if a file is bad."""
    _block_in_demo()
    tmp = Path(tempfile.mkdtemp())
    try:
        for name, f in (("accounts.csv", accounts), ("usage.csv", usage), ("tickets.csv", tickets)):
            (tmp / name).write_bytes(await f.read())
        try:
            loaded = load_dataset(tmp)
        except DatasetError as e:
            raise HTTPException(400, str(e))
        if UPLOAD_DIR.exists():
            shutil.rmtree(UPLOAD_DIR)
        shutil.copytree(tmp, UPLOAD_DIR)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if OUTCOMES_FILE.exists():
        OUTCOMES_FILE.unlink()
    _reload()
    return {"imported": True, "accounts": len(loaded), "source": STATE["source"]}


@app.delete("/api/upload")
def use_sample_data():
    _block_in_demo()
    if UPLOAD_DIR.exists():
        shutil.rmtree(UPLOAD_DIR)
    if OUTCOMES_FILE.exists():
        OUTCOMES_FILE.unlink()
    _reload()
    return {"source": STATE["source"], "accounts": len(STATE["accounts"])}


@app.get("/api/insights")
def insights():
    """For PMs: which complaint topics show up most among High/Medium-risk accounts."""
    counts: dict[str, dict] = {}
    for a in STATE["accounts"].values():
        if a["risk_level"] == "Low":
            continue
        for t in a["tickets"]:
            if t["sentiment"] != "negative":
                continue
            c = counts.setdefault(t["topic"], {"topic": t["topic"], "tickets": 0, "accounts": set(), "arr": 0})
            c["tickets"] += 1
            if a["account_id"] not in c["accounts"]:
                c["accounts"].add(a["account_id"])
                c["arr"] += a["arr"]
    rows = [{"topic": c["topic"], "negative_tickets": c["tickets"],
             "accounts_affected": len(c["accounts"]), "arr_affected": c["arr"]} for c in counts.values()]
    rows.sort(key=lambda r: r["arr_affected"], reverse=True)
    return rows


# Serve the built frontend from the same server (used by the live deployment).
# Must stay last so it does not shadow the /api routes above.
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="site")
