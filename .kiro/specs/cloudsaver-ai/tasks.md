# CloudSaver AI — Tasks

Legend: `[x]` done in the MVP, `[ ]` open work. When picking up an open task,
mark it in-progress here and check it off with the verifying test name.

## 1. Environment and data
- [x] 1.1 Create workspace-root venv (`.venv`) and install
  `cloudsaver-ai/requirements.txt` (streamlit, pandas, plotly, boto3, pytest).
- [x] 1.2 `sample_data.csv` with 26 resources covering EC2 (8), RDS (5),
  EBS (5), S3 (5), Lambda (2), CloudFront (1), Route53 (1), across
  dev/stage/prod and 5 regions.
- [x] 1.3 `data_loader.load_resources` with required-column validation
  (raises `ValueError`) — verified by `test_sample_data_loads`.
- [x] 1.4 `data_loader.monthly_spend_by_service` aggregation.

## 2. Rule engine (recommendations.py)
- [x] 2.1 Idle EC2 rule: CPU < 5%, zero connections, 90% savings —
  verified by `test_idle_ec2_detected`.
- [x] 2.2 Oversized RDS rule: CPU < 20%, < 5 connections, 45% savings —
  verified by `test_oversized_rds_detected`.
- [x] 2.3 Unused EBS rule: < 100 IOPS, > 14 days idle, $0.08/GB-month —
  verified by `test_unused_ebs_detected`.
- [x] 2.4 S3 lifecycle rule: > 60 days unaccessed, ≥ 50 GB, 40% savings.
- [x] 2.5 `compute_kpis` (monthly spend, potential savings, finding count)
  and `recommendation_details`.
- [x] 2.6 Negative case: active EC2 not flagged —
  verified by `test_active_ec2_not_flagged`.
- [x] 2.7 Savings constants documented at module top and mirrored in the
  README rule table.

## 3. Dashboard UI (app.py)
- [x] 3.1 KPI header (4 metrics, USD formatting, % of spend delta).
- [x] 3.2 Spend-by-service bar chart (Plotly Express).
- [x] 3.3 6-month spend trend area chart (derived from demo data).
- [x] 3.4 Prioritized recommendations table (priority via savings bins,
  sorted priority then savings desc).
- [x] 3.5 Selection multiselect (default top 3) with monthly/annual/new
  spend metrics.
- [x] 3.6 Current-vs-optimized bar chart and savings-by-type pie.
- [x] 3.7 CSV export of all recommendations.

## 4. Explanations (bedrock_explainer.py)
- [x] 4.1 Rule-based templated explanations per finding type, labelled
  `[Rule-based explanation]`.
- [x] 4.2 Opt-in Bedrock toggle in the UI with labelled warning + fallback
  on failure.
- [x] 4.3 boto3 imported lazily so demo mode needs no AWS SDK config.
- [ ] 4.4 Migrate `_bedrock_explain` from `invoke_model` to the Bedrock
  Converse API (`client.converse`), add a mocked test, and verify with real
  credentials in a credentialed environment.

## 5. Constraint-aware optimization (optimizer.py)
- [x] 5.1 `RISK_ALLOWED_TYPES` mapping (Conservative/Balanced/Aggressive) —
  verified by `test_conservative_excludes_compute_changes`.
- [x] 5.2 Production exclusion (environment tag + resource-id substring) —
  verified by `test_exclude_prod_removes_production_resources`.
- [x] 5.3 Greedy selection to target with per-resource dedup and
  monthly-cost cap.
- [x] 5.4 Feasibility result dict (selected, spend, required/selected
  savings, projected spend, annual savings, achieved %, target_met,
  reasons, plan, risks).
- [x] 5.5 Infeasible-target explanation (gap, blocked-by-risk $, blocked-
  as-prod $, remedies) — verified by `test_infeasible_target_explains_why`.
- [x] 5.6 Aggressive includes Oversized RDS —
  verified by `test_aggressive_includes_all_types`.
- [x] 5.7 Feasible target met with invariant checks —
  verified by `test_feasible_target_is_met`.
- [x] 5.8 Phased action plan (3 phases, only non-empty phases shown).
- [x] 5.9 Implementation-risk panel per selected finding type.
- [x] 5.10 Executive summary Markdown generator + UI download.

## 6. Hardening and cleanup (open)
- [ ] 6.1 Cache the findings computation (`@st.cache_data` on a wrapper)
  so `compute_kpis` stops re-running `build_recommendations` per rerun.
- [ ] 6.2 Replace the synthesized 6-month trend with a real `spend_history`
  input (optional CSV) while keeping the derived fallback.
- [ ] 6.3 Add a schema test for `load_resources` missing-column error.
- [ ] 6.4 Add a test that per-resource savings never exceed the resource's
  monthly cost after `eligible_pool` capping.
- [ ] 6.5 Add an end-to-end smoke test of `executive_summary` output shape
  (status line, plan, risks sections present).
- [ ] 6.6 Streamlit app smoke test: run `streamlit run app.py` headless,
  assert HTTP 200 and no import errors (AppTest from `streamlit.testing`).

## 7. Future (post-MVP, out of current scope)
- [ ] 7.1 Live AWS ingestion (Cost Explorer + Resource Groups Tagging API),
  read-only, credential-gated.
- [ ] 7.2 Region-aware pricing for savings estimates.
- [ ] 7.3 RI / Savings Plan coverage analysis.
