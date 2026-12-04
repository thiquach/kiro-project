"""Business constraint-aware optimization: pick recommendations that best meet a
savings target while respecting risk appetite and production-exclusion rules.
No real AWS resources are touched; this operates purely on the demo inventory."""
import pandas as pd

# What each risk appetite is allowed to touch (finding types).
RISK_ALLOWED_TYPES = {
    "Conservative": {"S3 Lifecycle Opportunity", "Unused EBS"},
    "Balanced": {"S3 Lifecycle Opportunity", "Unused EBS", "Idle EC2"},
    "Aggressive": {"S3 Lifecycle Opportunity", "Unused EBS", "Idle EC2", "Oversized RDS"},
}

# Implementation risk per finding type (for the risk panel and action plan).
TYPE_RISKS = {
    "Idle EC2": ("Low-Medium", "Reversible via snapshot; brief owner confirmation needed before stopping."),
    "Oversized RDS": ("Medium-High", "Requires maintenance window and validation; brief performance risk during cutover."),
    "Unused EBS": ("Low", "Snapshot-first makes this reversible; only risk is missed late reads."),
    "S3 Lifecycle Opportunity": ("Low", "Tiering is transparent to readers; retrieval costs apply for unexpected access."),
}

# Phased rollout: which finding types land in which phase.
PHASES = [
    ("Phase 1 - Week 1-2: Quick wins (low risk)",
     ["S3 Lifecycle Opportunity", "Unused EBS"]),
    ("Phase 2 - Week 3-4: Reversible compute changes",
     ["Idle EC2"]),
    ("Phase 3 - Month 2: Database right-sizing (maintenance window required)",
     ["Oversized RDS"]),
]


def eligible_pool(df: pd.DataFrame, recs: pd.DataFrame, risk_appetite: str,
                  exclude_prod: bool) -> pd.DataFrame:
    """Filter recommendations by risk appetite and (optionally) production resources.
    Deduplicates by resource so overlapping findings on the same resource are
    never counted twice, and caps each resource's savings at its monthly cost."""
    env = df.set_index("resource_id")["environment"]
    cost = df.set_index("resource_id")["monthly_cost"]

    pool = recs.copy()
    if pool.empty:
        return pool
    pool = pool.drop_duplicates(subset="resource_id", keep="first")
    pool = pool[pool.type.isin(RISK_ALLOWED_TYPES[risk_appetite])]
    if exclude_prod:
        pool = pool[pool.resource_id.map(env).str.lower() != "prod"]
        pool = pool[~pool.resource_id.str.contains("prod", case=False)]
    # cap savings at the resource's own monthly cost (guards double counting)
    pool = pool.assign(
        savings_monthly=pool.apply(
            lambda r: min(r.savings_monthly, float(cost.get(r.resource_id, r.savings_monthly))),
            axis=1,
        )
    )
    return pool


def select_recommendations(df: pd.DataFrame, recs: pd.DataFrame, target_pct: float,
                           risk_appetite: str, exclude_prod: bool) -> dict:
    """Greedy selection: highest-savings eligible findings first until the target
    monthly reduction is met. Returns selection, stats, plan and feasibility notes."""
    monthly_spend = float(df.monthly_cost.sum())
    required = monthly_spend * target_pct / 100.0

    pool = eligible_pool(df, recs, risk_appetite, exclude_prod)
    pool = pool.sort_values("savings_monthly", ascending=False)

    selected_rows, acc = [], 0.0
    for _, row in pool.iterrows():
        if acc >= required:
            break
        selected_rows.append(row)
        acc += float(row.savings_monthly)

    selected = pd.DataFrame(selected_rows) if selected_rows else recs.iloc[0:0]
    achieved_pct = (acc / required * 100.0) if required > 0 else 0.0
    target_met = acc >= required - 1e-9

    # ---- why (not) achievable ----
    total_possible = float(recs.savings_monthly.sum()) if not recs.empty else 0.0
    blocked_by_risk = recs[~recs.type.isin(RISK_ALLOWED_TYPES[risk_appetite])] if not recs.empty else recs
    blocked_by_prod = recs[recs.resource_id.map(df.set_index("resource_id")["environment"]).str.lower() == "prod"] \
        if not recs.empty and "environment" in df.columns else recs.iloc[0:0]

    reasons = []
    if target_met:
        reasons.append(f"Target met: ${acc:,.0f}/mo selected of ${required:,.0f}/mo required.")
    else:
        gap = required - acc
        reasons.append(
            f"Target not achievable within constraints: ${acc:,.0f}/mo available vs "
            f"${required:,.0f}/mo required (gap of ${gap:,.0f}/mo)."
        )
        if not blocked_by_risk.empty:
            reasons.append(
                f"{len(blocked_by_risk)} finding(s) worth ${blocked_by_risk.savings_monthly.sum():,.0f}/mo "
                f"are excluded at '{risk_appetite}' risk appetite (mostly compute/database changes)."
            )
        if exclude_prod and not blocked_by_prod.empty:
            reasons.append(
                f"{len(blocked_by_prod)} finding(s) worth ${blocked_by_prod.savings_monthly.sum():,.0f}/mo "
                f"sit in production and are excluded."
            )
        reasons.append(
            f"To close the gap: raise the risk appetite, allow production changes, or lower the "
            f"target to {acc / monthly_spend * 100:.1f}% of current spend."
        )

    # ---- phased action plan (only phases that contain selected work) ----
    plan = []
    for phase_name, types in PHASES:
        phase_items = selected[selected.type.isin(types)] if not selected.empty else selected
        if not phase_items.empty:
            plan.append({
                "phase": phase_name,
                "items": phase_items[["resource_id", "type", "action", "savings_monthly"]],
                "savings": float(phase_items.savings_monthly.sum()),
            })

    return {
        "selected": selected,
        "monthly_spend": monthly_spend,
        "required_savings": required,
        "selected_savings": acc,
        "projected_spend": monthly_spend - acc,
        "annual_savings": acc * 12,
        "target_pct": target_pct,
        "achieved_pct": achieved_pct,
        "target_met": target_met,
        "reasons": reasons,
        "plan": plan,
        "risks": {t: TYPE_RISKS[t] for t in selected.type.unique()} if not selected.empty else {},
        "total_possible": total_possible,
    }


def executive_summary(result: dict) -> str:
    """Markdown executive summary for management approval."""
    met = "MET" if result["target_met"] else "NOT MET"
    lines = [
        "# CloudSaver AI - Executive Summary",
        "",
        f"**Current monthly spend:** ${result['monthly_spend']:,.0f}",
        f"**Target cost reduction:** {result['target_pct']:.0f}% (${result['required_savings']:,.0f}/mo)",
        f"**Selected monthly savings:** ${result['selected_savings']:,.0f}",
        f"**Projected monthly spend:** ${result['projected_spend']:,.0f}",
        f"**Annualized savings:** ${result['annual_savings']:,.0f}",
        f"**Target status: {met}** ({result['achieved_pct']:.0f}% of required savings selected)",
        "",
        "## Implementation plan",
    ]
    for p in result["plan"]:
        lines.append(f"- **{p['phase']}** - ${p['savings']:,.0f}/mo")
        for _, item in p["items"].iterrows():
            lines.append(f"  - {item.resource_id} ({item.type}): {item.action}")
    lines += ["", "## Risks"]
    for t, (level, note) in result["risks"].items():
        lines.append(f"- **{t}** ({level}): {note}")
    lines += ["", "## Notes"]
    lines += [f"- {r}" for r in result["reasons"]]
    lines.append("")
    lines.append("_Generated from demo data. No real AWS resources were accessed or modified._")
    return "\n".join(lines)
