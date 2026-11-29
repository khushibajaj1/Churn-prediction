"""Transparent, rules-based customer health scoring.

Health starts at 100 and loses points for each risk signal. Every point lost is
recorded so the UI can explain *why* an account is flagged. Weights are plain
constants on purpose: easy to read, easy to argue about, easy to change.
Renewal timing does not reduce health; it raises how urgently an account is
ranked (see priority_score).
"""
from __future__ import annotations

W_LOGIN_DROP = 25      # logins fall >= 60% vs previous 30 days -> full penalty
W_FEATURE_DROP = 15    # 5 points per key feature abandoned, capped
W_UNRESOLVED = 20      # 7 points per open/pending ticket, capped
W_NEG_SENTIMENT = 15   # share of negative tickets (last 30 days) x weight
W_INACTIVITY = 10      # days since last login
W_BILLING = 5          # any unresolved billing ticket

HIGH_RISK_BELOW = 40
MEDIUM_RISK_BELOW = 70


def renewal_multiplier(days_to_renewal: int) -> float:
    if days_to_renewal <= 30:
        return 1.5
    if days_to_renewal <= 60:
        return 1.2
    if days_to_renewal <= 90:
        return 1.0
    return 0.8


def risk_level(health: int) -> str:
    if health < HIGH_RISK_BELOW:
        return "High"
    if health < MEDIUM_RISK_BELOW:
        return "Medium"
    return "Low"


def _pct_drop(prev: float, last: float) -> float:
    if prev <= 0:
        return 0.0
    return max(0.0, (prev - last) / prev * 100)


def score_account(account: dict, usage: dict, tickets: list[dict]) -> dict:
    """account: mrr/days_to_renewal. usage: login/feature stats.
    tickets: dicts already enriched with sentiment, topic, status, days_ago."""
    breakdown: list[dict] = []

    def add(key: str, points: float, reason: str) -> None:
        points = round(points)
        if points > 0:
            breakdown.append({"signal": key, "points": points, "reason": reason})

    drop = _pct_drop(usage["logins_prev_30d"], usage["logins_last_30d"])
    add("login_drop", min(drop / 60, 1) * W_LOGIN_DROP,
        f"Logins down {drop:.0f}% vs previous 30 days")

    lost = max(0, usage["key_features_prev"] - usage["key_features_last"])
    add("feature_drop", min(lost * 5, W_FEATURE_DROP),
        f"Stopped using {lost} key feature{'s' if lost != 1 else ''}")

    unresolved = [t for t in tickets if t["status"] in ("open", "pending")]
    add("unresolved_tickets", min(len(unresolved) * 7, W_UNRESOLVED),
        f"{len(unresolved)} unresolved support ticket{'s' if len(unresolved) != 1 else ''}")

    recent = [t for t in tickets if t["days_ago"] <= 30]
    if recent:
        neg_share = sum(1 for t in recent if t["sentiment"] == "negative") / len(recent)
        add("negative_sentiment", neg_share * W_NEG_SENTIMENT,
            f"{neg_share * 100:.0f}% of recent tickets are negative in tone")

    days_idle = usage["days_since_last_login"]
    if days_idle > 14:
        add("inactivity", W_INACTIVITY, f"No login for {days_idle} days")
    elif days_idle > 7:
        add("inactivity", W_INACTIVITY / 2, f"No login for {days_idle} days")

    if any(t["topic"] == "billing" and t["status"] in ("open", "pending") for t in tickets):
        add("billing_issue", W_BILLING, "Unresolved billing complaint")

    penalty = sum(b["points"] for b in breakdown)
    health = max(0, min(100, 100 - penalty))
    risk = 100 - health
    arr = account["mrr"] * 12
    revenue_at_risk = round(arr * risk / 100)
    mult = renewal_multiplier(account["days_to_renewal"])
    priority = round(revenue_at_risk * mult)

    breakdown.sort(key=lambda b: b["points"], reverse=True)
    return {
        "health_score": health,
        "risk_level": risk_level(health),
        "arr": arr,
        "revenue_at_risk": revenue_at_risk,
        "priority_score": priority,
        "renewal_multiplier": mult,
        "top_reasons": [b["reason"] for b in breakdown[:3]],
        "breakdown": breakdown,
        "unresolved_count": len(unresolved),
    }


def recommend_action(result: dict, days_to_renewal: int) -> dict:
    """Playbook: map the biggest signal (and renewal timing) to a next step."""
    signals = [b["signal"] for b in result["breakdown"]]
    level = result["risk_level"]
    if level == "Low":
        return {"action": "No action needed. Keep monitoring.", "urgency": "None"}
    top = signals[0] if signals else None
    if level == "High" and days_to_renewal <= 30:
        action, urgency = "Escalate: executive outreach before the renewal date.", "Within 48 hours"
    elif top == "unresolved_tickets" or "unresolved_tickets" in signals[:2]:
        action, urgency = "Resolve open tickets, then send a status update and offer a call.", "Within 48 hours"
    elif top == "billing_issue":
        action, urgency = "Escalate the billing issue to the customer's finance contact.", "Within 48 hours"
    elif top in ("login_drop", "feature_drop", "inactivity"):
        action, urgency = "Book a check-in call and share tips on the features they stopped using.", "This week"
    else:
        action, urgency = "Review recent tickets and reach out proactively.", "This week"
    if level == "Medium" and urgency == "Within 48 hours":
        urgency = "This week"
    return {"action": action, "urgency": urgency}
