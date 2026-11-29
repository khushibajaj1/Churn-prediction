
# RetainAI: Product Requirements Document \[PRD\]

|                    |                                                                                              |
|--------------------|----------------------------------------------------------------------------------------------|
| Title / Initiative | RetainAI: weekly at-risk account list and complaint-to-revenue insights for small SaaS teams |
| Date & Version     | 22 Nov 2026 · v1.1 (MVP built on synthetic data)                                             |
| Product POC        | Khushi                                                                                       |
| Design POC         | Khushi (solo project; Figma wireframes in progress)                                          |
| Tech POC           | Khushi                                                                                       |
| Marketing POC      | Not applicable (self-initiated portfolio project; no launch planned)                         |

## 1. Why? (Objective)

The reason this product should exist, for the business and for the people using it.

### For business

1.  Subscription companies lose revenue every time a customer cancels, and keeping a customer is generally cheaper than winning a new one.
2.  Warning signs sit in separate tools, so teams learn about unhappy customers when the cancellation arrives, which is too late to act.
3.  Goal: help small SaaS teams catch at-risk accounts early and protect renewal revenue.

### For users

1.  **CSMs** (Customer Success Managers) get one ranked list of who to contact this week, with reasons, instead of checking three tools and guessing.
2.  **Product managers** see which complaint topics sit behind the most at-risk revenue, so they can fix the right things first.

## 2. How do we measure success?

OKR = Objective and Key Results: one goal plus measurable results. Targets below are proposed and should be revised after user research.

### Associated OKR / Goal

**Objective:** catch at-risk customers before they cancel.

- Key result 1: contact at least 80% of high-risk accounts within 48 hours.
- Key result 2: CSMs rate the usefulness of the top-20 list at 4 out of 5 or higher.
- Key result 3: cut weekly account-review preparation time by half.

### Success metrics

| Type           | Metric                                                     |
|----------------|------------------------------------------------------------|
| **North Star** | Revenue saved from accounts that were flagged and acted on |
| Input          | % of high-risk accounts contacted within 48 hours          |
| Input          | CSM-rated usefulness of the top-20 list                    |
| Input          | Time spent preparing the weekly review, before and after   |

### Guardrail / do-not-disturb metrics

Guardrails are numbers that must not get worse while you chase the main goal.

- False-alert rate: flagged accounts CSMs mark as not at risk.
- Alert dismissal rate: a sign of alert fatigue.
- Customer-facing contact volume: CSMs should not start over-contacting customers.

## 3. Who are the users?

### Persona

### Primary: CSM (draft)

Works at a 50 to 500 person B2B SaaS company with no dedicated tooling team. Manages 50 to 150 accounts. Checks the helpdesk, product analytics, and billing separately.

### Secondary: Product manager

Decides what to fix and build next. Hears complaints in fragments and has no view of their revenue impact.

### Secondary: Support lead

Closes tickets with no view of which ones affect retention.

### Problems we are solving

| Need                     | Problem                                                     | Job to be done                                                                       |
|--------------------------|-------------------------------------------------------------|--------------------------------------------------------------------------------------|
| Know who needs attention | Signals are spread across tools; quiet customers are missed | “When I start my week, tell me which accounts need me, so I can act before renewal.” |
| Trust the prioritisation | Scores without reasons cannot be challenged or explained    | “Show me why an account is flagged, so I can explain it on the call.”                |
| Know what to do          | An alert with no next step creates work                     | “Suggest the next action, so I do not start from scratch.”                           |
| Fix what costs revenue   | PMs prioritise from opinions and loud feedback              | “Show which complaints put the most revenue at risk, so I fix those first.”          |

### How do we know these problems exist?

**Research pending.** Interviews completed: \[number\]. Top three patterns with counts: \[add\]. Direct quotes: \[add\]. Until these are filled in, the problems above are hypotheses. Desk research on larger customer-success platforms (third-party reviews) points to cost and setup effort as barriers for small teams; this still needs verifying.

5 Whys = asking “why?” repeatedly to reach the root cause. Draft below, to be tested in interviews.

1.  Why do customers cancel without warning? The team did not notice early signs.
2.  Why not? Signs are spread across three tools.
3.  Why are they not combined? Doing it by hand is slow, and there is no cheap tool for small teams.
4.  Why does that matter? CSMs fall back on instinct and contact the loudest customers.
5.  Root cause (hypothesis): no single, trusted, ranked view of risk.

## 4. Solution

### Brief of the solution

RetainAI combines support tickets, product usage, and renewal dates into a 0 to 100 health score. Every point lost is explained. Accounts are ranked by revenue at risk, boosted when renewal is near, each with a suggested action. CSMs log what happened. A second view groups complaints by topic and shows the revenue behind them.

| Signal             | Rule                                           | Max points |
|--------------------|------------------------------------------------|------------|
| Login drop         | Full penalty at a 60% drop vs previous 30 days | 25         |
| Unresolved tickets | 7 per open or pending ticket                   | 20         |
| Feature drop       | 5 per key feature no longer used               | 15         |
| Negative tone      | Share of recent tickets that are negative × 15 | 15         |
| Inactivity         | 10 if no login for over 14 days, 5 if over 7   | 10         |
| Billing issue      | Any unresolved billing ticket                  | 5          |

High risk is below 40, Medium 40 to 69, Low 70 and above. Priority = revenue at risk × renewal multiplier (1.5 within 30 days, 1.2 within 60, 1.0 within 90, else 0.8).

### Other alternatives considered, with prioritisation metrics

RICE = Reach × Impact × Confidence ÷ Effort. Scores are the author’s estimates, to be revised after research.

| Option                       | R   | I   | C   | E   | Score | Decision    |
|------------------------------|-----|-----|-----|-----|-------|-------------|
| Ranked weekly list           | 10  | 3   | 0.9 | 2   | 13.5  | Build       |
| Explainable health score     | 10  | 3   | 0.9 | 3   | 9.0   | Build       |
| Recommended action playbook  | 8   | 2   | 0.7 | 2   | 5.6   | Build       |
| Outcome logging              | 7   | 2   | 0.8 | 2   | 5.6   | Build       |
| Ticket sentiment and topic   | 8   | 2   | 0.8 | 3   | 4.3   | Build       |
| Live integrations            | 10  | 3   | 0.5 | 8   | 1.9   | Cut for MVP |
| Machine-learning churn model | 10  | 3   | 0.3 | 8   | 1.1   | Cut for MVP |
| Automated customer emails    | 5   | 2   | 0.3 | 5   | 0.6   | Cut for MVP |

**Why rules, not machine learning:** there is no real outcome data to learn from, and a CSM can inspect and trust visible rules. The outcome log creates the data needed to move to a model later.

## 5. Product flow (details of the product)

### Customer journey

| Stage         | Today                              | Pain                        | With RetainAI                                  |
|---------------|------------------------------------|-----------------------------|------------------------------------------------|
| Plan the week | Check helpdesk, analytics, billing | Slow; incomplete            | Open one ranked list                           |
| Investigate   | Read tickets, scan usage charts    | No clear reason for concern | See top reasons and point breakdown            |
| Decide        | Go on instinct                     | Loud customers win          | Read the suggested action and urgency          |
| Act           | Email or call                      | No context                  | Contact with ticket and usage evidence in hand |
| Review        | Memory or spreadsheet              | Nothing learned             | Log contacted, saved, or lost                  |

### Wireframes and flow diagram

Open weekly list → Open top account → Read reasons → Take suggested action → Log outcome → Feeds scoring

Low-fidelity layouts. Figma versions and a clickable prototype are still to be added.

    SCREEN 1: WEEKLY LIST
    +---------------------------+
    | Summary: accounts, high   |
    | risk, revenue at risk     |
    +---------------------------+
    | [All][High][Med][Low]     |
    | 1 Account A   18   Rs 3.6L|
    |   top reason              |
    | 2 Account B   23   Rs 3.5L|
    +---------------------------+

    SCREEN 2: ACCOUNT DETAIL
    +---------------------------+
    | Account A          18     |
    | [meter with pin]  High    |
    | Action + urgency          |
    | Why this score:           |
    |  logins down 77%    -25   |
    |  3 open tickets     -20   |
    | Usage / tickets           |
    | [note] [Contacted][Saved] |
    +---------------------------+

    SCREEN 3: INSIGHTS (PM)
    +---------------------------+
    | Complaints behind revenue |
    | Topic     Accts  Revenue  |
    | Bug         15   ######   |
    | Perf        10   ####     |
    | Billing      9   ###      |
    +---------------------------+

### User stories

1.  As a CSM, I want a ranked list of accounts needing attention, so I know who to contact first.
2.  As a CSM, I want to see why an account is flagged, so I can trust the score and explain it.
3.  As a CSM, I want a recommended action and deadline, so I do not decide from scratch.
4.  As a CSM, I want to log the outcome of my contact, so my team learns what works.
5.  As a CSM, I want to filter by risk level, so I can focus.
6.  As a CSM, I want to read each ticket with its tone, topic, and status, so I know what the customer said.
7.  As a CSM, I want to see login and feature-usage changes, so I can spot quietly fading accounts.
8.  As a PM, I want complaint topics ranked by revenue at risk, so I can prioritise fixes.

### User acceptance criteria

Acceptance criteria are the checks that decide whether a story is done.

| Story | Done when                                                                                  |
|-------|--------------------------------------------------------------------------------------------|
| 1     | List is sorted by priority score; each row shows name, health, revenue at risk, top reason |
| 2     | Detail lists every deduction; points lost add up to 100 minus the score                    |
| 3     | Each Medium or High account shows one action and urgency; Low shows “no action needed”     |
| 4     | Contacted, saved, lost, and an optional note can be saved; list and summary update         |
| 5     | Filter keeps ranking order and updates the count                                           |
| 6     | Tickets appear newest first with tone, topic, and status                                   |
| 7     | Shows 30-day logins with % change, key features used vs before, days since last login      |
| 8     | Topics ranked by revenue affected, with accounts and negative-ticket counts                |

### Edge cases

| Case                                        | Behaviour                                                                                      | Status          |
|---------------------------------------------|------------------------------------------------------------------------------------------------|-----------------|
| Account has no tickets                      | Scored on usage only                                                                           | Handled         |
| Zero logins in the earlier period           | No login-drop penalty (avoids dividing by zero)                                                | Handled         |
| Score would fall outside 0 to 100           | Clamped to the range                                                                           | Handled, tested |
| Unknown account or invalid outcome status   | Request rejected with an error                                                                 | Handled         |
| Several outcomes logged for one account     | Latest shown; full history kept                                                                | Handled         |
| Renewal date already passed                 | Treated as most urgent                                                                         | Handled         |
| Malformed or missing CSV columns            | Import is rejected with a plain-English error naming the file, row, or column; nothing changes | Handled, tested |
| New customers with under 60 days of history | Needs a separate rule; no baseline to compare                                                  | Not yet built   |
| Tickets in other languages                  | Tone detection may be unreliable                                                               | Not yet built   |

### Event tracking sheet

Events are user actions you record to measure success. The prototype writes them to backend/data/events.jsonl and shows counts at /api/events.

| Event              | Trigger                            | Question it answers                    |
|--------------------|------------------------------------|----------------------------------------|
| list_viewed        | CSM opens the weekly list          | Is the list used weekly?               |
| filter_applied     | Risk filter changed                | Which risk levels do CSMs focus on?    |
| account_opened     | Account detail opened (with rank)  | Do CSMs work from the top?             |
| outcome_logged     | Contacted, saved, or lost saved    | % contacted within 48 hours; save rate |
| alert_marked_wrong | CSM clicks “This flag looks wrong” | False-alert rate                       |
| insights_viewed    | Product insights tab opened        | Do PMs use the complaint view?         |

## 6. Tentative timelines

| Task                | Date                                                               | Status      |
|---------------------|--------------------------------------------------------------------|-------------|
| Leadership approval | Not applicable (solo); scope approved by author                    | Done        |
| Design ready        | \[add date\] · Figma wireframes and clickable prototype            | In progress |
| Prototype testing   | \[add date\] · 3 to 5 usability sessions                           | Not started |
| Development starts  | MVP already built on synthetic data; changes follow testing        | Done (v1)   |
| Beta launch         | \[add date\] · pilot with one real small team, if one can be found | Not started |

## 7. Dependencies

1.  **Infrastructure requirements:** Python 3.10+ and Node 18+ to run locally; a free hosting tier if a live demo is wanted.
2.  **Budget approvals:** none for the prototype. Optional language-model mode would add per-use API cost.
3.  **Partner support (APIs, partnerships):** not needed for the MVP. Integrations after MVP depend on helpdesk, analytics, and billing APIs (for example Zendesk, Mixpanel, Stripe). Language-model API is optional.
4.  **Internal dependencies:** a solo project, so design and tech sit with the author. External dependencies: interview participants, a public churn dataset for the backtest, and a pilot team.

## 8. Related documents

1.  **Tech planning document:** README and architecture in the GitHub repo (\[add link\]); scoring logic in `backend/app/scoring.py`.
2.  **Design planning document:** wireframes and Figma file (\[add link\]); usability test notes to follow.
3.  **Go-to-market planning:** not started. To outline: target segment, positioning statement, pricing hypothesis, first-pilot plan.

All data in this project is synthetic. The health score is a rules-based heuristic that has not been validated against real churn outcomes.
