"""Ticket analysis: sentiment + topic.

Default mode is a transparent rules-based analyzer (works offline, no API key).
Optional mode: set ANTHROPIC_API_KEY and the analyzer asks an LLM instead,
falling back to the rules if anything fails. Results are cached per ticket.
"""
from __future__ import annotations

import json
import os
import re

NEGATIVE = {
    "broken", "bug", "crash", "crashes", "crashed", "error", "errors", "fail", "fails",
    "failed", "failing", "slow", "unacceptable", "frustrated", "frustrating", "angry",
    "disappointed", "terrible", "awful", "worst", "useless", "cancel", "cancelling",
    "canceling", "refund", "overcharged", "charged", "wrong", "missing", "lost", "stuck",
    "unresponsive", "waiting", "still", "again", "ignored", "downtime", "outage", "issue",
    "issues", "problem", "problems", "doesn't", "doesnt", "not", "cannot", "can't", "cant",
    "never", "urgent", "escalate", "competitor", "switching",
}
POSITIVE = {
    "thanks", "thank", "great", "love", "awesome", "helpful", "perfect", "excellent",
    "happy", "resolved", "works", "working", "fixed", "appreciate", "amazing", "good",
}
STRONG_NEGATIVE = {
    "unacceptable", "cancel", "cancelling", "canceling", "refund", "worst", "terrible",
    "awful", "competitor", "switching", "escalate", "outage",
}

TOPIC_KEYWORDS = {
    "billing": ["invoice", "charged", "overcharged", "refund", "billing", "payment", "subscription", "price", "pricing"],
    "bug": ["bug", "crash", "error", "broken", "fails", "failed", "not working", "doesn't work", "stuck"],
    "performance": ["slow", "lag", "timeout", "loading", "performance", "downtime", "outage"],
    "feature_request": ["feature", "wish", "would be great", "please add", "request", "integration", "support for"],
    "how_to": ["how do", "how to", "help me", "setup", "set up", "onboarding", "guide", "documentation"],
}

_cache: dict[str, dict] = {}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z']+", text.lower())


def analyze_rules(text: str) -> dict:
    tokens = _tokens(text)
    if not tokens:
        return {"sentiment_score": 0.0, "sentiment": "neutral", "topic": "other"}
    neg = sum(1 for t in tokens if t in NEGATIVE)
    strong = sum(1 for t in tokens if t in STRONG_NEGATIVE)
    pos = sum(1 for t in tokens if t in POSITIVE)
    raw = (pos - neg - strong) / max(len(tokens) ** 0.5, 1)
    score = max(-1.0, min(1.0, raw))
    if score <= -0.25:
        label = "negative"
    elif score >= 0.25:
        label = "positive"
    else:
        label = "neutral"
    lowered = text.lower()
    topic = "other"
    best = 0
    for name, words in TOPIC_KEYWORDS.items():
        hits = sum(1 for w in words if w in lowered)
        if hits > best:
            best, topic = hits, name
    return {"sentiment_score": round(score, 2), "sentiment": label, "topic": topic}


def _analyze_llm(text: str) -> dict | None:
    """Optional LLM analyzer. Returns None on any failure so rules take over."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic  # optional dependency: pip install anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = (
            "Classify this customer support ticket. Reply with JSON only, no other text: "
            '{"sentiment": "negative|neutral|positive", "topic": '
            '"billing|bug|performance|feature_request|how_to|other"}\n\nTicket:\n' + text
        )
        msg = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
        )
        data = json.loads(msg.content[0].text.strip())
        sentiment = data["sentiment"]
        if sentiment not in {"negative", "neutral", "positive"}:
            return None
        score = {"negative": -0.7, "neutral": 0.0, "positive": 0.7}[sentiment]
        return {"sentiment_score": score, "sentiment": sentiment, "topic": data.get("topic", "other")}
    except Exception:
        return None


def analyze_ticket(ticket_id: str, text: str) -> dict:
    if ticket_id in _cache:
        return _cache[ticket_id]
    result = _analyze_llm(text) or analyze_rules(text)
    _cache[ticket_id] = result
    return result
