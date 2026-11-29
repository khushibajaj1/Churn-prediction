# RetainAI

A calm, minimal tool that tells small SaaS teams **which customers to call this week, and why**. It combines support tickets, product usage, and renewal dates into one ranked list with an explainable health score, a suggested action, and outcome logging. A second view shows product managers which complaint topics sit behind the most at-risk revenue.

> Self-initiated product management project. Sample data is **synthetic** (50 fake accounts, 155 fake tickets). The health score is **rules-based**, not a trained model, and every point it removes is explained on screen.

![RetainAI dashboard](docs/screenshot.png)
<!-- Add a screenshot at docs/screenshot.png after you run the app -->

**Live demo:** [add your link here] (free hosting: the first load after idle can take about a minute to wake up)

## The problem

Customer Success Managers (CSMs) at small SaaS companies manage 50 to 150 accounts. Warning signs that a customer is about to cancel are spread across the helpdesk, product analytics, and billing tools. Nobody combines them, so CSMs prioritise by instinct, quiet customers get missed, and the company learns about unhappiness when the cancellation arrives.

**Job to be done:** "When I start my week, tell me which accounts need me, so I can act before renewal."

## Features

| Feature | Where |
|---|---|
| Ranked "accounts to call" list, filter by risk | Accounts tab |
| Explainable 0 to 100 health score with points lost per signal | Account detail |
| Ticket sentiment and topic, open/resolved status | Account detail |
| Recommended action with urgency | Account detail |
| Outcome logging: contacted, saved, lost, with a note | Account detail |
| "This flag looks wrong" button (tracks the false-alert rate) | Account detail |
| Complaint topics ranked by revenue at risk (for PMs) | Insights tab |
| Import your own CSV data, with plain-English errors | Data tab |
| Event tracking written to a local file | `backend/data/events.jsonl` |

### Scoring (`backend/app/scoring.py`)

| Signal | Max points removed |
|---|---|
| Logins down vs previous 30 days (full penalty at 60% drop) | 25 |
| Unresolved tickets (7 each) | 20 |
| Key features abandoned (5 each) | 15 |
| Share of recent tickets with negative tone | 15 |
| Days since last login | 10 |
| Unresolved billing ticket | 5 |

High risk is below 40, Medium 40 to 69, Low 70 and above.
Revenue at risk = yearly revenue × (100 − health) / 100.
Priority = revenue at risk × renewal multiplier (1.5 within 30 days, 1.2 within 60, 1.0 within 90, else 0.8).

## Run it

You need **Python 3.10+** and **Node.js 18+**.

**Terminal 1: backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Terminal 2: frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs: http://127.0.0.1:8000/docs

**Tests**

```bash
cd backend
pytest
```

## Import your own data

Open the **Data** tab and choose three CSV files with these columns:

| File | Columns |
|---|---|
| `accounts.csv` | `account_id, name, plan, seats, mrr, days_to_renewal` |
| `usage.csv` | `account_id, logins_prev_30d, logins_last_30d, key_features_prev, key_features_last, days_since_last_login` |
| `tickets.csv` | `ticket_id, account_id, days_ago, subject, body, status` (open, pending, or resolved) |

The files in `backend/data/` are working examples. Files are checked before anything changes; if one has a problem you get a message naming the file, row, or column. "Use sample data" switches back.

## Optional: language-model ticket analysis

By default tickets are analysed with transparent keyword rules, so no account or key is needed. To use a language model instead:

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your-key    # Windows PowerShell: $env:ANTHROPIC_API_KEY="your-key"
```

If a call fails, the app falls back to the rules. This path has not been tested against the live API.

## Deploy (single service)

The `Dockerfile` builds the React app and serves it from the FastAPI server, so one free service hosts everything.

1. Push the repo to GitHub.
2. On render.com: New → Web Service → choose the repo → Language: Docker → Instance type: Free → Create.
3. The live demo runs with `DEMO_MODE=true`, which switches off data import and reset so visitors cannot overwrite each other's data. Logged outcomes are shared between visitors and are cleared whenever the service restarts.

## Product documents

| Document | Contents |
|---|---|
| [PRD](docs/PRD.md) ([web page](docs/PRD.html)) | Why, success metrics, users, solution, product flow, timelines, dependencies, related docs |
| [User stories](docs/user-stories.md) | 8 stories with acceptance criteria |
| [Competitive teardown](docs/teardown.md) | Gainsight, ChurnZero, Intercom across 6 criteria (template to complete) |
| [Wireframes](docs/wireframes.md) | Core screens and design decisions |

## Structure

```
retainai/
├── backend/   app/ (main.py, scoring.py, sentiment.py) · data/ (sample CSVs, generator) · tests/
├── frontend/  src/ (App.jsx, api.js, styles.css, components/)
└── docs/      PRD, user stories, teardown, wireframes
```

## Known limitations

- Sample data is synthetic, so nothing is claimed about real-world accuracy.
- The score is a hand-built heuristic and has not been validated against real churn outcomes.
- Data comes from CSV files. There are no live integrations.
- Single user, no login; outcomes and events are stored in local files.
- Customers with under 60 days of history are scored like everyone else (no baseline rule yet).

## Roadmap

- **Now:** CSV import, explainable score, ranked list, insights, outcome logging, event tracking.
- **Next:** helpdesk, billing, and analytics integrations; Slack weekly digest; adjustable weights.
- **Later:** a model trained on logged outcomes; upsell detection.
