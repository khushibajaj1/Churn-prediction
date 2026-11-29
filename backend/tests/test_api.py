import io
import shutil
import pytest
from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def isolated_files(tmp_path, monkeypatch):
    """Keep tests from touching real outcomes, events, or uploaded data."""
    monkeypatch.setattr(main, "OUTCOMES_FILE", tmp_path / "outcomes.json")
    monkeypatch.setattr(main, "EVENTS_FILE", tmp_path / "events.jsonl")
    monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path / "uploaded")
    main._reload()
    yield
    main._reload()


def _csv(name):
    return (main.DATA / name).read_bytes()


def _files(accounts=None, usage=None, tickets=None):
    return {
        "accounts": ("accounts.csv", io.BytesIO(accounts or _csv("accounts.csv")), "text/csv"),
        "usage": ("usage.csv", io.BytesIO(usage or _csv("usage.csv")), "text/csv"),
        "tickets": ("tickets.csv", io.BytesIO(tickets or _csv("tickets.csv")), "text/csv"),
    }


def test_health_and_50_accounts():
    body = client.get("/api/health").json()
    assert body["accounts_loaded"] == 50 and body["source"] == "sample"


def test_accounts_ranked_by_priority():
    rows = client.get("/api/accounts").json()
    scores = [r["priority_score"] for r in rows]
    assert len(rows) == 50 and scores == sorted(scores, reverse=True)


def test_filter_and_detail():
    high = client.get("/api/accounts", params={"level": "High"}).json()
    assert all(r["risk_level"] == "High" for r in high)
    detail = client.get(f"/api/accounts/{high[0]['account_id']}").json()
    assert detail["breakdown"] and detail["tickets"] is not None
    assert client.get("/api/accounts/NOPE").status_code == 404


def test_outcome_logging_and_event():
    aid = client.get("/api/accounts").json()[0]["account_id"]
    assert client.post(f"/api/accounts/{aid}/outcome", json={"status": "contacted", "note": "Called"}).status_code == 200
    assert client.get(f"/api/accounts/{aid}").json()["outcome"]["status"] == "contacted"
    assert client.get("/api/events").json()["outcome_logged"] == 1
    assert client.post(f"/api/accounts/{aid}/outcome", json={"status": "bogus"}).status_code == 422


def test_false_alert_rate():
    high = client.get("/api/accounts", params={"level": "High"}).json()[0]["account_id"]
    assert client.post("/api/events", json={"event": "alert_marked_wrong", "account_id": high}).status_code == 200
    s = client.get("/api/summary").json()
    assert s["false_alert_count"] == 1 and s["false_alert_pct"] > 0
    assert client.post("/api/events", json={"event": "nope"}).status_code == 422


def test_upload_valid_then_reset():
    r = client.post("/api/upload", files=_files())
    assert r.status_code == 200 and r.json()["source"] == "uploaded"
    assert client.get("/api/health").json()["source"] == "uploaded"
    assert client.delete("/api/upload").json()["source"] == "sample"


def test_upload_missing_column_gives_clear_error():
    bad = b"account_id,name\nA1,Acme\n"
    r = client.post("/api/upload", files=_files(accounts=bad))
    assert r.status_code == 400 and "missing column" in r.json()["detail"]
    assert client.get("/api/health").json()["source"] == "sample"  # nothing changed


def test_upload_bad_number_and_unknown_account():
    accounts = b"account_id,name,plan,seats,mrr,days_to_renewal\nA1,Acme,Growth,five,1000,30\n"
    r = client.post("/api/upload", files=_files(accounts=accounts))
    assert r.status_code == 400 and "must be a number" in r.json()["detail"]
    tickets = b"ticket_id,account_id,days_ago,subject,body,status\nT1,ZZZ,2,Hi,Hello,open\n"
    r = client.post("/api/upload", files=_files(tickets=tickets))
    assert r.status_code == 400


def test_demo_mode_blocks_import_and_reset(monkeypatch):
    monkeypatch.setattr(main, "DEMO_MODE", True)
    assert client.get("/api/config").json()["demo_mode"] is True
    assert client.post("/api/upload", files=_files()).status_code == 403
    assert client.delete("/api/upload").status_code == 403
    assert client.delete("/api/outcomes").status_code == 403
    # normal use still works in demo mode
    aid = client.get("/api/accounts").json()[0]["account_id"]
    assert client.post(f"/api/accounts/{aid}/outcome", json={"status": "contacted"}).status_code == 200
