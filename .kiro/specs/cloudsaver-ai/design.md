# CloudSaver AI — Design

## Architecture
```
sample_data.csv
      │
      ▼
data_loader.py        load_resources (schema validation), monthly_spend_by_service
      │
      ▼
recommendations.py    build_recommendations (rule engine), compute_kpis,
      │               recommendation_details
      ▼
optimizer.py         eligible_pool → select_recommendations (greedy),
      │               executive_summary (Markdown)
      ▼
app.py               Streamlit UI: KPIs, charts, table, selection/simulation,
                      explanations, CSV export, optimizer panel, exec summary
      ▲
bedrock_explainer.py explain(details, use_bedrock) — optional, side channel
```

**Layering rule**: logic modules (`data_loader`, `recommendations`,
`optimizer`, `bedrock_explainer`) are pure and Streamlit-free; `app.py` owns
all UI, session state, and formatting. Tests target the logic modules
directly.

## Data flow and state
1. On each run, `app.py` loads the CSV, computes KPIs, and builds findings —
   all derived from the same in-memory DataFrame (no persistence).
2. Selection state is a Streamlit multiselect (no session state needed for
   the core loop). The executive summary is cached in
   `st.session_state["exec_summary"]` so the download button survives
   reruns.
3. The optimizer is recomputed on every widget change (slider, radio,
   checkbox); it is cheap over the demo dataset.

## Rule engine (recommendations.py)
- Single `build_recommendations(df)` iterates rows and applies four
  mutually exclusive rules keyed on `service` + telemetry thresholds.
- All money rates are module-level constants:
  `EC2_ONDEMAND_HOURLY`, `RDS_DOWN_SIZE_SAVINGS_PCT = 0.45`,
  `EBS_GB_MONTH = 0.08`, `S3_IA_SAVINGS_PCT = 0.40`,
  `S3_LIFECYCLE_MIN_GB = 50`.
- `compute_kpis` recomputes findings to derive potential savings and
  finding count (see tasks: cache instead).

## Optimizer (optimizer.py)
- **Eligibility**: `eligible_pool` filters by `RISK_ALLOWED_TYPES[risk]`,
  drops duplicate resource IDs, optionally removes production (tag or
  resource-id match), and caps savings at the resource's monthly cost.
- **Selection**: sort eligible pool by savings descending; greedily take
  rows until accumulated savings ≥ required = spend × target%.
- **Explainability**: on failure, quantifies the gap, the $ blocked by
  risk appetite, the $ blocked as production, and suggests remedies
  (raise appetite, allow prod, lower target to achievable %).
- **Plan**: `PHASES` maps finding types to a 3-phase rollout; only phases
  containing selected work are emitted.
- **Executive summary**: pure Markdown builder over the result dict;
  includes status line (MET / NOT MET), plan, risks, and reasons.

## Explanations (bedrock_explainer.py)
- `explain(details, use_bedrock)` — rule templates keyed by finding type
  produce labelled `[Rule-based explanation] ...` text.
- Bedrock path is opt-in; on any exception it raises, and `app.py` catches,
  warns with the reason, and re-renders the rule-based explanation.
- **Known gap**: current implementation calls `invoke_model` with a
  `prompt` kwarg; must migrate to the Converse API (`client.converse`)
  before real use (tracked in tasks).

## UI composition (app.py)
1. Title + demo-mode caption.
2. KPI row (4 metrics).
3. Spend-by-service bar; 6-month trend area (synthesized from current
   total: 0.86…1.05 factors).
4. Prioritized recommendations table (priority assigned via
   `pd.cut` on savings; sorted priority then savings desc).
5. Multiselect simulation: metrics row, current-vs-optimized bar,
   savings-by-type pie, per-finding explanations with engine radio.
6. Export CSV.
7. Constraint-aware optimizer section: slider/radio/checkbox inputs,
   result metrics, current-vs-target-vs-optimized bar, selected-actions
   expander, risks list, phased plan, exec summary button + download.
8. Safety footer caption.

## Trade-offs and decisions
- **Rules over ML**: thresholds are explainable and demo-friendly; a
  learned model needs data we don't have.
- **Greedy over knapsack/ILP**: at MVP scale the optimum gap is negligible
  and greedy selection is trivially explainable (highest savings first).
- **Derived trend over real history**: keeps the demo self-contained; the
  README labels it as derived.
- **Per-resource dedup + cost cap**: conservative guard against
  double-counted savings — the credibility of the whole tool rests on
  never overstating savings.

## Testing strategy
- `test_recommendations.py`: one-row DataFrames per rule (positive), plus
  negative cases (active EC2 not flagged), plus sample-CSV load.
- `test_optimizer.py`: risk gating (Conservative excludes compute),
  Aggressive includes RDS, prod exclusion respected, feasible target met,
  infeasible target explains why.
- Bedrock path is intentionally untested (requires credentials); the
  fallback path is the tested contract.

## Risks
- Savings math is demo-grade; production use would need real pricing
  lookups per region/instance class.
- Bedrock call shape is wrong until the Converse migration lands.
- Streamlit rerun model recomputes the engine per interaction — fine at
  26 rows, would need caching at inventory scale.
