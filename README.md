# Customer Support Ticket Dashboard

An end-to-end analytics project: synthetic support-ticket data → SQL/Python
analysis → an interactive ops dashboard that surfaces SLA compliance,
recurring issue categories, and agent performance.

Built to mirror the day-to-day metrics a support/ops team actually tracks
(ticket volume, resolution time, SLA breaches, CSAT) rather than a generic
"pretty chart" demo.

## What it does

- **Generates realistic ticket data** (`generate_data.py`) — 3,000 tickets
  across 8 issue categories, 4 priority levels, 3 intake channels, and 8
  agents, with resolution times drawn from skewed distributions so the data
  behaves like real support data (most tickets close fast, a long tail
  takes much longer).
- **Analyzes it in SQL** (`analysis.sql`) — 8 queries covering top-line KPIs,
  category/agent/channel breakdowns, monthly trend, and an "at-risk queue"
  of currently open tickets already past SLA.
- **Analyzes it in Python** (`analysis.py`, pandas) — computes the same KPIs
  programmatically and exports them to `dashboard/data.json`.
- **Visualizes it** (`dashboard/index.html`) — a single-file interactive
  dashboard (Chart.js, no build step) showing:
  - Top-line KPIs: total/open/resolved tickets, avg resolution time, SLA
    compliance %, avg CSAT
  - Monthly ticket volume trend
  - SLA compliance by priority level
  - Ticket volume and breach rate by category
  - Top 3 categories driving SLA breaches
  - Channel comparison (Email / Chat / Phone)
  - Agent performance leaderboard

## Tech stack

Python (pandas, numpy) · SQL · HTML/CSS/JS · Chart.js

## How to run it

```bash
pip install pandas numpy
python generate_data.py     # writes data/support_tickets.csv
python analysis.py          # writes dashboard/data.json, prints KPI summary
```

Then open `dashboard/index.html` directly in a browser (or serve the
`dashboard/` folder with any static file server) to view the interactive
console.

To run the SQL queries, load `data/support_tickets.csv` into SQLite (or any
SQL engine) as a table named `support_tickets`, then run `analysis.sql`.

```bash
sqlite3 support.db <<EOF
.mode csv
.import data/support_tickets.csv support_tickets
EOF
sqlite3 support.db < analysis.sql
```

## Project structure

```
support-dashboard/
├── generate_data.py       # synthetic dataset generator
├── analysis.sql           # SQL analysis queries
├── analysis.py            # pandas analysis + KPI export
├── data/
│   └── support_tickets.csv
├── dashboard/
│   ├── index.html         # interactive dashboard
│   └── data.json          # generated KPI data (dashboard reads this)
└── README.md
```

## Notes on the dataset

This is a **synthetic dataset generated for portfolio purposes** — it is
not real customer data. It's built to reflect realistic patterns (e.g.
higher-priority tickets resolve faster, some categories like "Account
Access" have higher breach rates than others) so the analysis and
dashboard are meaningful, but the numbers are simulated, not sourced from
an employer or client.

## Suggested resume bullet

> Built an end-to-end support-ticket analytics dashboard (Python, SQL,
> JavaScript) analyzing 3,000+ tickets to surface SLA compliance, recurring
> issue categories, and agent performance metrics — mirrors the
> troubleshooting-and-reporting workflow of a technical/product support role.
