# Tech Steering — CloudSaver AI

## Stack
- **Language**: Python 3.14 (venv at the workspace root `.venv`; created with
  `python -m venv .venv`).
- **UI**: Streamlit (wide layout), Plotly Express / Graph Objects for charts.
- **Data**: pandas DataFrames over a local CSV (`sample_data.csv`).
- **Optional AI**: Amazon Bedrock via boto3 (lazy import, `bedrock-runtime`,
  `us-east-1`, `anthropic.claude-3-haiku-20240307-v1:0`).
- **Tests**: pytest, run with `.\.venv\Scripts\python.exe -m pytest
  cloudsaver-ai\tests -q` from the workspace root (or `pytest tests/ -v` from
  inside `cloudsaver-ai/` with the venv active).

## Architecture in one line
`sample_data.csv → data_loader (validate + summarize) → recommendations (rule
engine) → optimizer (greedy, constraint-aware selection) → app.py (Streamlit
UI, charts, simulation, export)`, with `bedrock_explainer` as an optional
side channel for explanations.

## Rules of engagement
- **No real AWS calls.** The app must never invoke AWS APIs to list, modify,
  or delete resources. boto3 is used only for Bedrock text generation, and
  only when the user opts in and credentials exist.
- **Graceful fallback.** Any Bedrock failure surfaces as a labelled warning
  and falls back to rule-based explanation. The demo must never break.
- **Pure functions for logic.** `recommendations.py`, `optimizer.py`, and
  `data_loader.py` stay Streamlit-free and side-effect-free so they are unit
  testable; `app.py` owns all UI and state.
- **Documented money math.** Every savings rate is a named constant at the
  top of `recommendations.py` (e.g. `RDS_DOWN_SIZE_SAVINGS_PCT = 0.45`,
  `EBS_GB_MONTH = 0.08`, `S3_IA_SAVINGS_PCT = 0.40`). Change a number, update
  the README rule table in the same commit.
- **No double counting.** The optimizer deduplicates findings per resource
  and caps each resource's savings at its own monthly cost.
- **Data contract.** `load_resources` enforces the required column set
  (`resource_id, service, type, region, monthly_cost, cpu_util,
  connection_count, iops, last_access_days, size_gb, environment`) and
  raises `ValueError` on missing columns. New telemetry columns go through
  this validator.
- **Testing style**: build small one-row DataFrames in tests to hit each rule
  branch (see `tests/test_recommendations.py`); use the real sample CSV for
  optimizer integration tests.

## Known technical debt
- `_bedrock_explain` uses `invoke_model` with a `prompt` kwarg and reads a
  `completion` key; the correct path is the Bedrock **Converse API**
  (`client.converse(...)`). It is mocked/untested — migrate when wiring real
  credentials.
- The 6-month spend trend is synthesized from the current monthly total
  (demo placeholder), not from real history.
- `app.py` recomputes `build_recommendations` inside `compute_kpis`; a
  single cached computation (`@st.cache_data`) would avoid duplicate work.

## Environment notes (Windows / PowerShell)
- Activate: `.\.venv\Scripts\Activate.ps1` — or skip activation and call
  `.\.venv\Scripts\python.exe` directly.
- `requirements.txt` lives in `cloudsaver-ai/`, not the workspace root.
- Streamlit: `streamlit run app.py` from `cloudsaver-ai/`.
