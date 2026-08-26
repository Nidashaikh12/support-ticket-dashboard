"""
analysis.py
Loads the synthetic support ticket dataset, computes the KPIs a support/ops
team would actually track, and exports:
  1. A printed console summary (for quick sanity-checking)
  2. dashboard/data.json — powers the interactive dashboard.html

Run: python analysis.py
"""

import json
import pandas as pd
import numpy as np

df = pd.read_csv("data/support_tickets.csv", parse_dates=["created_at", "resolved_at"])

resolved = df[df["status"] == "Resolved"].copy()

# ---------- 1. Top-line KPIs ----------
kpis = {
    "total_tickets": int(len(df)),
    "resolved_tickets": int(len(resolved)),
    "open_tickets": int(len(df) - len(resolved)),
    "avg_resolution_hours": round(float(resolved["resolution_hours"].mean()), 1),
    "median_resolution_hours": round(float(resolved["resolution_hours"].median()), 1),
    "sla_compliance_pct": round(float(100 * (1 - resolved["sla_breached"].mean())), 1),
    "avg_csat": round(float(resolved["csat_score"].mean()), 2),
}

# ---------- 2. By category ----------
by_category = (
    resolved.groupby("category")
    .agg(
        ticket_count=("ticket_id", "count"),
        avg_resolution_hours=("resolution_hours", "mean"),
        breach_rate_pct=("sla_breached", lambda s: 100 * s.mean()),
    )
    .round(1)
    .sort_values("ticket_count", ascending=False)
    .reset_index()
)

# ---------- 3. By agent ----------
by_agent = (
    resolved.groupby("agent")
    .agg(
        tickets_handled=("ticket_id", "count"),
        avg_resolution_hours=("resolution_hours", "mean"),
        sla_compliance_pct=("sla_breached", lambda s: 100 * (1 - s.mean())),
        avg_csat=("csat_score", "mean"),
    )
    .round(2)
    .sort_values("sla_compliance_pct", ascending=False)
    .reset_index()
)

# ---------- 4. Monthly trend ----------
monthly = (
    df.set_index("created_at")
    .resample("MS")
    .size()
    .rename("tickets_created")
    .reset_index()
)
monthly["month"] = monthly["created_at"].dt.strftime("%Y-%m")

# ---------- 5. Priority breakdown ----------
by_priority = (
    resolved.groupby("priority")
    .agg(
        ticket_count=("ticket_id", "count"),
        avg_resolution_hours=("resolution_hours", "mean"),
        breach_rate_pct=("sla_breached", lambda s: 100 * s.mean()),
    )
    .round(1)
    .reset_index()
)
priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
by_priority["sort"] = by_priority["priority"].map(priority_order)
by_priority = by_priority.sort_values("sort").drop(columns="sort")

# ---------- 6. Channel comparison ----------
by_channel = (
    resolved.groupby("channel")
    .agg(
        ticket_count=("ticket_id", "count"),
        avg_resolution_hours=("resolution_hours", "mean"),
        avg_csat=("csat_score", "mean"),
    )
    .round(2)
    .sort_values("avg_csat", ascending=False)
    .reset_index()
)

# ---------- 7. Top recurring breach drivers ----------
top_breach_categories = (
    resolved.groupby("category")["sla_breached"]
    .agg(breaches="sum", total="count")
    .assign(breach_rate_pct=lambda d: round(100 * d["breaches"] / d["total"], 1))
    .sort_values("breaches", ascending=False)
    .head(3)
    .reset_index()
)

output = {
    "kpis": kpis,
    "by_category": by_category.to_dict(orient="records"),
    "by_agent": by_agent.to_dict(orient="records"),
    "monthly": monthly[["month", "tickets_created"]].to_dict(orient="records"),
    "by_priority": by_priority.to_dict(orient="records"),
    "by_channel": by_channel.to_dict(orient="records"),
    "top_breach_categories": top_breach_categories.to_dict(orient="records"),
}

import os
os.makedirs("dashboard", exist_ok=True)
with open("dashboard/data.json", "w") as f:
    json.dump(output, f, indent=2)

print("=== TOP-LINE KPIs ===")
for k, v in kpis.items():
    print(f"{k:28s}: {v}")

print("\n=== TOP 3 CATEGORIES DRIVING SLA BREACHES ===")
print(top_breach_categories.to_string(index=False))

print("\nWrote dashboard/data.json")
