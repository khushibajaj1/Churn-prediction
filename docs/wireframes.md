# Wireframes

Low-fidelity layouts for the three core screens. The built UI in `frontend/` follows these. For a portfolio, redraw them in Figma and save PNG exports in this folder.

## Design decisions

- **One main job per screen.** Screen 1 answers "who do I call?", screen 2 answers "why, and what do I say?", screen 3 answers "what happened?".
- **Reasons beside every number.** A score without reasons is not trusted.
- **List and detail side by side.** CSMs move through accounts quickly without losing their place.
- **Colour is never the only signal.** Risk is shown by number and label as well as colour.

## Screen 1: Weekly accounts to call

```
┌──────────────────────────────────────────────────────────────────────┐
│ RetainAI            [ Accounts to call ] [ Product insights ]        │
├──────────────────────────────────────────────────────────────────────┤
│ Accounts: 50 │ High risk: 12 │ Revenue at risk: ₹39.3 L │ Contacted: 0% │
├──────────────────────────────┬───────────────────────────────────────┤
│ Ranked by revenue at risk    │ (Screen 2: account detail)            │
│ [All][High][Medium][Low]     │                                       │
│ 1  Driftwood Travel    18    │                                       │
│    Logins down 77%…   ₹3.6L  │                                       │
│ 2  Ember Foods         23    │                                       │
│    Logins down 53%…   ₹3.5L  │                                       │
│ 3  …                         │                                       │
└──────────────────────────────┴───────────────────────────────────────┘
```

## Screen 2: Account detail

```
┌───────────────────────────────────────────────────────┐
│ Driftwood Travel                               18     │
│ Growth plan · 40 seats · renews in 28 days   High risk│
│ [██████████░░░░░░░░░░░░ meter, pin at 18]             │
│ ┌ Recommended action · Within 48 hours ─────────────┐ │
│ │ Escalate: executive outreach before renewal.      │ │
│ └───────────────────────────────────────────────────┘ │
│ Why this score                                        │
│  Logins down 77% vs previous 30 days        −25 ████  │
│  3 unresolved support tickets               −20 ███   │
│  Stopped using 4 key features               −15 ██    │
│ Usage, last 30 days   [Logins] [Features] [Last login]│
│ Support tickets       subject · tone · topic · status │
│ Log what happened     [note…]                         │
│  [Mark contacted] [Mark saved] [Mark lost]            │
└───────────────────────────────────────────────────────┘
```

## Screen 3: Product insights (for PMs)

```
┌───────────────────────────────────────────────────────────┐
│ Which complaints sit behind at-risk revenue               │
│ Topic        Accounts  Negative tickets  Revenue affected │
│ Bug             15          32           ████████ ₹43.9 L │
│ Performance     10          18           ██████   ₹35.8 L │
│ Billing          9          14           ████     ₹23.6 L │
└───────────────────────────────────────────────────────────┘
```
