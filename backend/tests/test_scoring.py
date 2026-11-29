from app.scoring import renewal_multiplier, risk_level, score_account, recommend_action
from app.sentiment import analyze_rules

HEALTHY_USAGE = {"logins_prev_30d": 100, "logins_last_30d": 110, "key_features_prev": 5,
                 "key_features_last": 5, "days_since_last_login": 1}
ACCT = {"mrr": 10000, "days_to_renewal": 100}


def test_healthy_account_scores_high():
    r = score_account(ACCT, HEALTHY_USAGE, [])
    assert r["health_score"] == 100
    assert r["risk_level"] == "Low"
    assert r["revenue_at_risk"] == 0


def test_alex_example_is_high_risk():
    usage = {"logins_prev_30d": 100, "logins_last_30d": 55, "key_features_prev": 6,
             "key_features_last": 4, "days_since_last_login": 9}
    tickets = [
        {"status": "open", "days_ago": 3, "sentiment": "negative", "topic": "bug"},
        {"status": "open", "days_ago": 5, "sentiment": "negative", "topic": "billing"},
        {"status": "pending", "days_ago": 8, "sentiment": "negative", "topic": "bug"},
        {"status": "resolved", "days_ago": 12, "sentiment": "neutral", "topic": "how_to"},
    ]
    r = score_account({"mrr": 35000, "days_to_renewal": 30}, usage, tickets)
    assert r["risk_level"] == "High"
    assert len(r["top_reasons"]) == 3
    assert r["priority_score"] == round(r["revenue_at_risk"] * 1.5)


def test_score_never_leaves_0_to_100():
    usage = {"logins_prev_30d": 100, "logins_last_30d": 0, "key_features_prev": 8,
             "key_features_last": 0, "days_since_last_login": 60}
    tickets = [{"status": "open", "days_ago": 1, "sentiment": "negative", "topic": "billing"}] * 10
    r = score_account(ACCT, usage, tickets)
    assert 0 <= r["health_score"] <= 100


def test_every_point_lost_is_explained():
    usage = {"logins_prev_30d": 100, "logins_last_30d": 40, "key_features_prev": 5,
             "key_features_last": 4, "days_since_last_login": 3}
    r = score_account(ACCT, usage, [])
    assert 100 - r["health_score"] == sum(b["points"] for b in r["breakdown"])


def test_renewal_multiplier_and_levels():
    assert renewal_multiplier(10) > renewal_multiplier(100)
    assert risk_level(20) == "High" and risk_level(55) == "Medium" and risk_level(90) == "Low"


def test_low_risk_gets_no_action():
    r = score_account(ACCT, HEALTHY_USAGE, [])
    assert recommend_action(r, 100)["urgency"] == "None"


def test_sentiment_and_topic():
    neg = analyze_rules("Charged twice, this billing problem is unacceptable. Please refund.")
    assert neg["sentiment"] == "negative" and neg["topic"] == "billing"
    pos = analyze_rules("Thanks, works great now. Really appreciate the help!")
    assert pos["sentiment"] == "positive"
