"""CloudSaver AI - AWS Cost Optimization Dashboard (hackathon MVP)."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data_loader import load_resources, monthly_spend_by_service
from recommendations import build_recommendations, compute_kpis, recommendation_details
from bedrock_explainer import explain

st.set_page_config(page_title="CloudSaver AI", page_icon="💰", layout="wide")

# ---------------------------------------------------------------- requirements / design notes
# Requirements (concise):
#  R1 Show monthly AWS spend + potential savings KPIs.
#  R2 Detect idle EC2, oversized RDS, unused EBS, S3 optimization opportunities.
#  R3 Interactive cost charts + prioritized recommendations.
#  R4 Select recommendations, simulate monthly/annual savings.
#  R5 Optional Bedrock (boto3) plain-English explanations; fallback to rule-based.
#  R6 Demo mode without AWS credentials (sample data).
#  R7 Export recommendations to CSV.
# Design: sample_data.csv -> pandas -> rule engine (recommendations.py) -> Streamlit UI
#         + Plotly charts + selection state -> simulation + CSV export. No real AWS calls.

st.title("💰 CloudSaver AI")
st.caption("AWS cost optimization dashboard — demo mode with realistic sample data.")

# ---------------------------------------------------------------- data
DATA_PATH = Path(__file__).parent / "sample_data.csv"
df = load_resources(DATA_PATH)

# ---------------------------------------------------------------- KPI header
kpis = compute_kpis(df)
monthly_spend = kpis["monthly_spend"]
potential_savings = kpis["potential_savings"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Monthly AWS Spend", f"${monthly_spend:,.0f}")
c2.metric("Potential Monthly Savings", f"${potential_savings:,.0f}",
          f"{(potential_savings / monthly_spend * 100):.1f}% of spend")
c3.metric("Annualized Savings", f"${potential_savings * 12:,.0f}")
c4.metric("Findings", f"{kpis['finding_count']} resources")

# ---------------------------------------------------------------- spend by service
spend = monthly_spend_by_service(df)
fig_spend = px.bar(
    spend, x="service", y="monthly_cost", color="service",
    title="Monthly Spend by Service (USD)",
    labels={"monthly_cost": "Monthly cost ($)", "service": "Service"},
)
fig_spend.update_layout(showlegend=False)
st.plotly_chart(fig_spend, width="stretch")

# ---------------------------------------------------------------- spend trend (derived demo trend)
trend = pd.DataFrame({
    "month": pd.period_range("2025-04", periods=6, freq="M").astype(str),
    "spend": [monthly_spend * f for f in (0.86, 0.90, 0.93, 0.97, 1.0, 1.05)],
})
fig_trend = px.area(trend, x="month", y="spend", title="Spend Trend (last 6 months, derived from demo data)")
st.plotly_chart(fig_trend, width="stretch")

# ---------------------------------------------------------------- recommendations
recs = build_recommendations(df)
if recs.empty:
    st.info("No optimization opportunities found. Nice!")
    st.stop()

priority_order = {"High": 0, "Medium": 1, "Low": 2}
recs_sorted = recs.sort_values(
    by=["savings_monthly"], ascending=False
).assign(
    priority=lambda d: pd.cut(d.savings_monthly, bins=[-1, 100, 500, 1e9],
                              labels=["Low", "Medium", "High"]).astype(str)
)
recs_sorted["__p"] = recs_sorted.priority.map(priority_order)
recs_sorted = recs_sorted.sort_values(["__p", "savings_monthly"], ascending=[True, False])

st.subheader("Prioritized Recommendations")
st.dataframe(
    recs_sorted[["resource_id", "service", "type", "priority", "reason",
                "savings_monthly"]],
    width="stretch", hide_index=True,
)

# ---------------------------------------------------------------- selection + simulation
st.subheader("Select recommendations to simulate")
selection = st.multiselect(
    "Choose findings",
    options=recs_sorted.resource_id.tolist(),
    default=recs_sorted.head(3).resource_id.tolist(),
    format_func=lambda rid: f"{rid} — ${recs_sorted.set_index('resource_id').loc[rid, 'savings_monthly']:,.0f}/mo",
)

selected = recs_sorted[recs_sorted.resource_id.isin(selection)]
sel_monthly = selected.savings_monthly.sum()

if not selected.empty:
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Selected Monthly Savings", f"${sel_monthly:,.0f}")
    sc2.metric("Selected Annual Savings", f"${sel_monthly * 12:,.0f}")
    sc3.metric("New Monthly Spend", f"${monthly_spend - sel_monthly:,.0f}")

    fig_sim = go.Figure()
    fig_sim.add_trace(go.Bar(x=["Current", "Optimized"], y=[monthly_spend, monthly_spend - sel_monthly],
                             marker_color=["#ff4b4b", "#21c7a8"], text=[f"${monthly_spend:,.0f}", f"${monthly_spend - sel_monthly:,.0f}"],
                             textposition="auto"))
    fig_sim.update_layout(title="Simulated Monthly Spend", yaxis_title="USD")
    st.plotly_chart(fig_sim, width="stretch")

    # savings by recommendation type
    by_type = selected.groupby("type").savings_monthly.sum().reset_index()
    fig_type = px.pie(by_type, names="type", values="savings_monthly",
                      title="Selected Savings by Finding Type")
    st.plotly_chart(fig_type, width="stretch")

    # ---------------------------------------------------------------- explanations
    st.subheader("Plain-English Explanations")
    explain_mode = st.radio(
        "Explanation engine", ["Rule-based (offline)", "Amazon Bedrock (if credentials available)"],
        index=0, horizontal=True,
    )
    use_bedrock = explain_mode.startswith("Amazon Bedrock")
    for _, row in selected.iterrows():
        st.markdown(f"**{row.resource_id}** ({row.service} · {row.type} · save ${row.savings_monthly:,.0f}/mo)")
        try:
            st.info(explain(recommendation_details(row), use_bedrock=use_bedrock))
        except Exception as exc:  # Bedrock unavailable -> labeled fallback
            st.warning(f"Bedrock unavailable ({exc}). Using rule-based explanation.")
            st.info(explain(recommendation_details(row), use_bedrock=False))
else:
    st.info("Select one or more recommendations to simulate savings.")

# ---------------------------------------------------------------- export
st.subheader("Export")
st.download_button(
    "Download recommendations (CSV)",
    recs_sorted.drop(columns=["__p"]).to_csv(index=False).encode("utf-8"),
    file_name="cloudsaver_recommendations.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------- constraint-aware optimization
st.divider()
st.subheader("🎯 Business Constraint-Aware Optimization")
st.caption("Set a savings target and constraints; CloudSaver AI picks the best eligible actions. "
           "Overlapping findings are deduplicated so savings are never double-counted.")

from optimizer import select_recommendations, executive_summary

opt_c1, opt_c2, opt_c3 = st.columns(3)
with opt_c1:
    target_pct = st.slider("Target cost reduction", 5, 60, 20, 5, help="Percent of current monthly spend to remove")
with opt_c2:
    risk_appetite = st.radio("Risk appetite", ["Conservative", "Balanced", "Aggressive"], horizontal=True)
with opt_c3:
    exclude_prod = st.checkbox("Exclude production resources", value=True)

result = select_recommendations(df, recs, target_pct, risk_appetite, exclude_prod)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Projected Monthly Spend", f"${result['projected_spend']:,.0f}")
k2.metric("Annual Savings", f"${result['annual_savings']:,.0f}")
k3.metric("Target Achievement", f"{result['achieved_pct']:.0f}%")
k4.metric("Required Savings", f"${result['required_savings']:,.0f}/mo")

if result["target_met"]:
    st.success(" ".join(result["reasons"]))
else:
    st.warning(" ".join(result["reasons"]))

if not result["selected"].empty:
    fig_opt = go.Figure()
    fig_opt.add_trace(go.Bar(
        x=["Current", "Target", "Optimized"],
        y=[result["monthly_spend"], result["monthly_spend"] - result["required_savings"], result["projected_spend"]],
        marker_color=["#ff4b4b", "#888888", "#21c7a8"],
        text=[f"${result['monthly_spend']:,.0f}", f"${result['monthly_spend'] - result['required_savings']:,.0f}", f"${result['projected_spend']:,.0f}"],
        textposition="auto",
    ))
    fig_opt.update_layout(title="Current vs Target vs Optimized Spend", yaxis_title="USD")
    st.plotly_chart(fig_opt, width="stretch")

    with st.expander("Selected actions for this target", expanded=True):
        st.dataframe(
            result["selected"][["resource_id", "service", "type", "savings_monthly", "action"]],
            width="stretch", hide_index=True,
        )

    st.markdown("**Implementation risks**")
    for ftype, (level, note) in result["risks"].items():
        st.markdown(f"- **{ftype}** — {level}: {note}")

    st.markdown("**Phased action plan**")
    for phase in result["plan"]:
        st.markdown(f"- **{phase['phase']}** — ${phase['savings']:,.0f}/mo")
else:
    st.info("No eligible recommendations under the current constraints. Loosen the risk appetite or "
            "allow production resources.")

# ---------------------------------------------------------------- executive summary
if st.button("📋 Generate Executive Summary"):
    st.session_state["exec_summary"] = executive_summary(result)

if "exec_summary" in st.session_state:
    st.markdown("---")
    st.markdown(st.session_state["exec_summary"])
    st.download_button(
        "Download executive summary (Markdown)",
        st.session_state["exec_summary"].encode("utf-8"),
        file_name="cloudsaver_executive_summary.md",
        mime="text/markdown",
    )


st.markdown("---")
st.caption("Demo mode: sample data only. No real AWS resources are read or modified.")
