# User stories

Format: *As a [user], I want [goal], so that [benefit].*

### 1. Weekly ranked list
As a **CSM**, I want a ranked list of accounts that need attention, so that I know who to contact first.
- Accounts are sorted by revenue at risk, boosted for near renewals.
- Each row shows name, health score, revenue at risk, and the top reason.

### 2. Understand the score
As a **CSM**, I want to see why an account is flagged, so that I can trust the score and explain it to the customer.
- Detail view lists every signal that lowered the score with its points.
- Points lost add up exactly to 100 minus the health score.

### 3. Know what to do next
As a **CSM**, I want a recommended action and deadline, so that I do not have to decide from scratch.
- Each at-risk account shows one action and an urgency (within 48 hours, this week).
- Low-risk accounts show no action needed.

### 4. Log the outcome
As a **CSM**, I want to record that I contacted an account and whether it was saved or lost, so that my team can learn what works.
- Statuses: contacted, saved, lost; optional note.
- The list and summary update after logging.

### 5. Focus by risk
As a **CSM**, I want to filter by High, Medium, or Low risk, so that I can focus on the accounts that matter.
- Filter applies to the ranked list without losing the ranking order.

### 6. Read the evidence
As a **CSM**, I want to see each ticket with its sentiment, topic, and status, so that I can check what the customer actually said before I call.
- Tickets are listed newest first with tone, topic, and open/resolved status.

### 7. See usage trends
As a **CSM**, I want to see login and feature-usage changes, so that I can spot accounts that are quietly fading.
- Shows logins in the last 30 days with % change, key features used vs before, and days since last login.

### 8. Link complaints to revenue
As a **product manager**, I want to see which complaint topics affect the most at-risk revenue, so that I can prioritise fixes by business impact.
- Table groups negative tickets from High and Medium accounts by topic.
- Shows accounts affected and yearly revenue affected per topic.
