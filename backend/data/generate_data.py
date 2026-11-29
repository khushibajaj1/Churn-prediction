"""Generate SYNTHETIC sample data: 50 accounts, their usage, and support tickets.

All data is fake and created with a fixed random seed so results are repeatable.
Run:  python data/generate_data.py
"""
import csv
import random
from pathlib import Path

random.seed(42)
OUT = Path(__file__).parent

COMPANIES = [
    "Northwind Labs", "Brightpath Studio", "Kiteline Logistics", "Orchid Analytics", "Maple & Oak Co",
    "Bluefin Retail", "Helio Works", "Quantum Bakery", "Redwood Legal Tech", "Sparrow Health",
    "Lumen Education", "Pinecrest Realty", "Atlas Freight", "Cobalt Creative", "Driftwood Travel",
    "Ember Foods", "Fathom Media", "Granite Builders", "Harbor Finance", "Ivy Interiors",
    "Juniper Dental", "Keystone HR", "Lighthouse Pay", "Meridian Outdoors", "Nimbus Cloudware",
    "Oakline Pharmacy", "Pivot Fitness", "Quill Publishing", "Riverbend Farms", "Summit Robotics",
    "Tidal Energy", "Umbra Games", "Vertex Auto", "Willow Design", "Xylo Music",
    "Yarrow Wellness", "Zephyr Airlines Co", "Aster Insurance", "Birchwood Cafe", "Cedar Textiles",
    "Dune Solar", "Elmstreet Pets", "Foxglove Beauty", "Gable Hardware", "Hazel Learning",
    "Indigo Telecom", "Jasper Mining", "Kestrel Security", "Larkspur Events", "Mosaic Careers",
]
PLANS = [("Starter", 4000), ("Growth", 12000), ("Business", 30000)]  # monthly price in INR

NEG = [
    ("Export is broken again", "The export button fails every time and we are still waiting for a fix. This is unacceptable, we need reports for our client today."),
    ("Charged twice this month", "We were overcharged on the latest invoice. Please refund the extra payment, this billing problem keeps happening."),
    ("App is very slow", "Dashboard loading is terrible since last week. Timeouts every few minutes, our team is frustrated and losing time."),
    ("Nobody replied to my ticket", "I raised this issue two weeks ago and was ignored. If this is not fixed soon we will consider switching to a competitor."),
    ("Integration keeps failing", "The sync error is back. Data is missing and wrong in our reports. Urgent, please escalate."),
    ("Cannot log in for my team", "Several users are locked out and stuck. This outage is the worst we have had, we may cancel."),
]
NEU = [
    ("How do I add a new user?", "Could you help me with the steps to add a new team member and set their role? Looking at the documentation but need a guide."),
    ("Feature request: dark mode", "It would be great to have dark mode. Please add it to the roadmap when possible."),
    ("Question about invoice copy", "Can you send me a copy of last month's invoice for our records?"),
    ("Need help with setup", "We are setting up the workspace for a new project and want to know how to import our data."),
]
POS = [
    ("Thanks, works great now", "Thank you for the quick fix. Everything is working perfectly and the team loves the new update."),
    ("Great support", "Really appreciate the helpful answer, issue resolved. Awesome service."),
]

ARCHETYPES = ["healthy"] * 26 + ["slipping"] * 12 + ["at_risk"] * 12
random.shuffle(ARCHETYPES)

accounts, usage, tickets = [], [], []
tid = 1000

for i, (name, kind) in enumerate(zip(COMPANIES, ARCHETYPES), start=1):
    aid = f"A{i:03d}"
    plan, price = random.choice(PLANS)
    seats = random.randint(5, 80)
    mrr = price + seats * random.choice([150, 200, 250])
    accounts.append({
        "account_id": aid, "name": name, "plan": plan, "seats": seats,
        "mrr": mrr, "days_to_renewal": random.choice([12, 20, 28, 35, 45, 58, 75, 95, 140, 200, 280]),
    })

    prev = random.randint(60, 220)
    if kind == "healthy":
        last = int(prev * random.uniform(0.9, 1.25))
        f_prev = random.randint(4, 8); f_last = min(8, f_prev + random.choice([0, 0, 1]))
        idle = random.randint(0, 5)
        n_neg, n_neu, n_pos, n_open = random.choice([0, 0, 1]), random.randint(0, 2), random.randint(0, 2), 0
    elif kind == "slipping":
        last = int(prev * random.uniform(0.55, 0.85))
        f_prev = random.randint(4, 8); f_last = f_prev - random.choice([0, 1, 1, 2])
        idle = random.randint(6, 14)
        n_neg, n_neu, n_pos, n_open = random.randint(1, 2), random.randint(0, 2), 0, random.choice([0, 1, 1])
    else:
        last = int(prev * random.uniform(0.15, 0.5))
        f_prev = random.randint(5, 8); f_last = max(0, f_prev - random.randint(2, 4))
        idle = random.randint(12, 30)
        n_neg, n_neu, n_pos, n_open = random.randint(3, 5), random.randint(0, 1), 0, random.randint(2, 4)

    usage.append({
        "account_id": aid, "logins_prev_30d": prev, "logins_last_30d": last,
        "key_features_prev": f_prev, "key_features_last": f_last, "days_since_last_login": idle,
    })

    batch = [("neg", random.choice(NEG)) for _ in range(n_neg)] + \
            [("neu", random.choice(NEU)) for _ in range(n_neu)] + \
            [("pos", random.choice(POS)) for _ in range(n_pos)]
    random.shuffle(batch)
    open_left = n_open
    for tag, (subject, body) in batch:
        tid += 1
        if tag == "neg" and open_left > 0:
            status, open_left = random.choice(["open", "pending"]), open_left - 1
        elif tag == "neg":
            status = random.choice(["resolved", "pending"] if kind == "at_risk" else ["resolved"])
        else:
            status = "resolved"
        tickets.append({
            "ticket_id": f"T{tid}", "account_id": aid, "days_ago": random.randint(1, 28),
            "subject": subject, "body": body, "status": status,
        })


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


write("accounts.csv", accounts)
write("usage.csv", usage)
write("tickets.csv", tickets)
print(f"Wrote {len(accounts)} accounts, {len(usage)} usage rows, {len(tickets)} tickets to {OUT}")
