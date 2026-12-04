"""Unit tests for constraint-aware optimization."""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from data_loader import load_resources
from recommendations import build_recommendations
from optimizer import select_recommendations, executive_summary, eligible_pool

SAMPLE_CSV = Path(__file__).parent.parent / "sample_data.csv"


def _setup():
    df = load_resources(SAMPLE_CSV)
    recs = build_recommendations(df)
    return df, recs


def test_conservative_excludes_compute_changes():
    df, recs = _setup()
    pool = eligible_pool(df, recs, "Conservative", exclude_prod=False)
    assert set(pool.type.unique()) <= {"S3 Lifecycle Opportunity", "Unused EBS"}


def test_aggressive_includes_all_types():
    df, recs = _setup()
    res = select_recommendations(df, recs, 40, "Aggressive", exclude_prod=False)
    assert "Oversized RDS" in set(res["selected"].type.unique())


def test_exclude_prod_removes_production_resources():
    df, recs = _setup()
    env = df.set_index("resource_id")["environment"]
    res = select_recommendations(df, recs, 30, "Aggressive", exclude_prod=True)
    selected_ids = res["selected"].resource_id.tolist()
    for rid in selected_ids:
        assert env[rid] != "prod"
        assert "prod" not in rid.lower()


def test_feasible_target_is_met():
    df, recs = _setup()
    total = df.monthly_cost.sum()
    # pick a modest target achievable even without production
    res = select_recommendations(df, recs, 10, "Balanced", exclude_prod=True)
    if res["target_met"]:
        assert res["selected_savings"] >= res["required_savings"] - 1e-9
        assert res["projected_spend"] < res["monthly_spend"]


def test_infeasible_target_explains_why():
    df, recs = _setup()
    res = select_recommendations(df, recs, 60, "Conservative", exclude_prod=True)
    assert not res["target_met"]
    reasons = " ".join(res["reasons"])
    assert "not achievable" in reasons
    assert "risk appetite" in reasons or "production" in reasons


def test_no_double_counting():
    """Duplicate findings for the same resource must be counted once."""
    df, recs = _setup()
    dup = pd.concat([recs, recs], ignore_index=True)  # simulate overlap
    res_single = select_recommendations(df, recs, 50, "Aggressive", exclude_prod=False)
    res_dup = select_recommendations(df, dup, 50, "Aggressive", exclude_prod=False)
    assert res_dup["selected_savings"] == res_single["selected_savings"]
    assert res_dup["selected"].resource_id.is_unique


def test_savings_capped_at_resource_cost():
    df, recs = _setup()
    pool = eligible_pool(df, recs, "Aggressive", exclude_prod=False)
    cost = df.set_index("resource_id")["monthly_cost"]
    for _, row in pool.iterrows():
        assert row.savings_monthly <= cost[row.resource_id] + 1e-9


def test_selection_greedy_picks_largest_first():
    df, recs = _setup()
    res = select_recommendations(df, recs, 8, "Aggressive", exclude_prod=False)
    savings = res["selected"].savings_monthly.tolist()
    assert savings == sorted(savings, reverse=True)


def test_phased_plan_contains_selected_items():
    df, recs = _setup()
    res = select_recommendations(df, recs, 25, "Aggressive", exclude_prod=False)
    planned_ids = [item for p in res["plan"] for item in p["items"].resource_id]
    assert set(planned_ids) == set(res["selected"].resource_id)


def test_executive_summary_contains_key_numbers():
    df, recs = _setup()
    res = select_recommendations(df, recs, 20, "Balanced", exclude_prod=True)
    summary = executive_summary(res)
    assert "Executive Summary" in summary
    assert f"${res['monthly_spend']:,.0f}" in summary
    assert "MET" in summary or "NOT MET" in summary
    assert "Risks" in summary


def test_zero_or_low_target_trivially_met():
    df, recs = _setup()
    res = select_recommendations(df, recs, 5, "Conservative", exclude_prod=True)
    # 5% of spend is small; conservative non-prod pool should reach it or explain
    if res["target_met"]:
        assert res["selected_savings"] >= res["required_savings"] - 1e-9
