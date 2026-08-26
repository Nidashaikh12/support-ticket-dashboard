"""
generate_data.py
Generates a realistic synthetic customer-support ticket dataset for the
Customer Support Ticket Dashboard project.

Run: python generate_data.py
Output: data/support_tickets.csv
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_TICKETS = 3000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)

CATEGORIES = {
    "Login Issue": {"weight": 0.18, "base_hours": 3, "sla_hours": 8},
    "Billing Question": {"weight": 0.15, "base_hours": 6, "sla_hours": 24},
    "Bug Report": {"weight": 0.20, "base_hours": 18, "sla_hours": 48},
    "Feature Request": {"weight": 0.10, "base_hours": 40, "sla_hours": 96},
    "Account Access": {"weight": 0.14, "base_hours": 4, "sla_hours": 8},
    "Performance / Slow Load": {"weight": 0.08, "base_hours": 20, "sla_hours": 48},
    "Data Export Error": {"weight": 0.07, "base_hours": 10, "sla_hours": 24},
    "Integration Failure": {"weight": 0.08, "base_hours": 24, "sla_hours": 48},
}

PRIORITIES = {"Low": 0.30, "Medium": 0.42, "High": 0.20, "Critical": 0.08}
PRIORITY_MULTIPLIER = {"Low": 1.4, "Medium": 1.0, "High": 0.7, "Critical": 0.4}

AGENTS = [
    "A. Rao", "B. Fernandes", "C. Menon", "D. Iyer", "E. Shah",
    "F. Kulkarni", "G. Nair", "H. Verma",
]

CHANNELS = {"Email": 0.45, "Chat": 0.35, "Phone": 0.20}


def weighted_choice(options: dict, n: int) -> np.ndarray:
    keys = list(options.keys())
    probs = np.array(list(options.values()))
    probs = probs / probs.sum()
    return np.random.choice(keys, size=n, p=probs)


def main():
    n = N_TICKETS
    categories = weighted_choice({k: v["weight"] for k, v in CATEGORIES.items()}, n)
    priorities = weighted_choice(PRIORITIES, n)
    channels = weighted_choice(CHANNELS, n)
    agents = np.random.choice(AGENTS, size=n)

    span_days = (END_DATE - START_DATE).days
    # slight upward trend in ticket volume across the year + weekday skew
    day_offsets = np.random.triangular(0, span_days * 0.65, span_days, n).astype(int)
    created = [START_DATE + timedelta(days=int(d), hours=int(np.random.uniform(8, 20))) for d in day_offsets]

    resolution_hours = []
    for cat, pri in zip(categories, priorities):
        base = CATEGORIES[cat]["base_hours"] * PRIORITY_MULTIPLIER[pri]
        # right-skewed noise (some tickets take much longer)
        noise = np.random.lognormal(mean=0, sigma=0.6)
        hours = max(0.25, base * noise)
        resolution_hours.append(round(hours, 2))

    sla_target = [CATEGORIES[c]["sla_hours"] for c in categories]
    sla_breached = [1 if rh > st else 0 for rh, st in zip(resolution_hours, sla_target)]

    # 4% of tickets still open (no resolution yet) — realistic for a live system
    open_mask = np.random.rand(n) < 0.04
    resolved_at = []
    status = []
    for c, rh, op in zip(created, resolution_hours, open_mask):
        if op:
            resolved_at.append(None)
            status.append("Open")
        else:
            resolved_at.append(c + timedelta(hours=rh))
            status.append("Resolved")

    csat = []
    for pri, breached, op in zip(priorities, sla_breached, open_mask):
        if op:
            csat.append(np.nan)
            continue
        base_score = 4.4 if not breached else 3.1
        score = np.clip(np.random.normal(base_score, 0.7), 1, 5)
        csat.append(round(score))

    df = pd.DataFrame({
        "ticket_id": [f"TCK-{10000 + i}" for i in range(n)],
        "created_at": created,
        "resolved_at": resolved_at,
        "category": categories,
        "priority": priorities,
        "channel": channels,
        "agent": agents,
        "status": status,
        "resolution_hours": [None if op else rh for rh, op in zip(resolution_hours, open_mask)],
        "sla_target_hours": sla_target,
        "sla_breached": [None if op else b for b, op in zip(sla_breached, open_mask)],
        "csat_score": csat,
    })

    df = df.sort_values("created_at").reset_index(drop=True)
    df.to_csv("data/support_tickets.csv", index=False)
    print(f"Wrote {len(df)} tickets to data/support_tickets.csv")
    print(df.head())


if __name__ == "__main__":
    main()
