# Structure Steering — CloudSaver AI

## Repository layout
```
kiro-project/                  # workspace root; .venv lives here
├── .venv/                     # Python virtual environment (root, not per-project)
├── .kiro/
│   ├── steering/              # product.md, tech.md, structure.md (this file)
│   └── specs/cloudsaver-ai/   # requirements.md, design.md, tasks.md
└── cloudsaver-ai/             # the product
    ├── app.py                 # Streamlit UI: KPIs, charts, selection, export,
    │                          #   constraint optimizer, executive summary
    ├── data_loader.py         # CSV load + schema validation + spend summaries
    ├── recommendations.py     # rule engine: findings, savings math, KPIs
    ├── optimizer.py           # risk appetite, prod exclusion, greedy selection,
    │                          #   phased plan, executive summary (Markdown)
    ├── bedrock_explainer.py   # rule-based + optional Bedrock explanations
    ├── sample_data.csv        # 26-row demo AWS inventory
    ├── requirements.txt        # streamlit, pandas, plotly, boto3, pytest
    ├── README.md              # user docs + rule/threshold tables
    └── tests/
        ├── test_recommendations.py   # one-row-DataFrame tests per finding rule
        └── test_optimizer.py         # risk appetite, prod exclusion, feasibility
```

## Module responsibilities (who owns what)
- **app.py** — presentation only. Builds charts, holds session state, formats
  numbers. No business rules.
- **recommendations.py** — the single source of truth for finding thresholds
  and savings rates.
- **optimizer.py** — the single source of truth for risk appetite mappings,
  phase ordering, and target feasibility reasoning.
- **data_loader.py** — the only module allowed to touch the CSV / schema.
- **bedrock_explainer.py** — the only module allowed to import boto3.

## Conventions
- Flat module names inside `cloudsaver-ai/` (no package `__init__.py`);
  tests reach them via `sys.path.insert(0, parent)`. Keep that pattern for
  new modules rather than introducing a package mid-project.
- Docstrings: one-line purpose at the top of every module and function.
- Findings DataFrame columns: `resource_id, service, type, priority, reason,
  savings_monthly, action` — `priority` is derived in `app.py` (Low/Medium/
  High by savings bins), not in the engine.
- Finding-type strings are load-bearing: `"Idle EC2"`, `"Oversized RDS"`,
  `"Unused EBS"`, `"S3 Lifecycle Opportunity"`. They key `RISK_ALLOWED_TYPES`,
  `TYPE_RISKS`, `PHASES`, and the explainer templates — never rename one
  without grepping for all five usages.
- Charts use `width="stretch"`; KPIs use `st.metric` with USD formatting
  (`${value:,.0f}`).
- Docs tables in `README.md` must mirror `RISK_ALLOWED_TYPES` and the
  threshold constants in `recommendations.py`.

## Where new code goes
- New finding type → rule in `recommendations.py` + entry in
  `RISK_ALLOWED_TYPES`, `TYPE_RISKS`, `PHASES` (optimizer) + template in
  `bedrock_explainer.py` + README table row + tests in both test files.
- New chart/section → `app.py`, data from an existing or new pure module.
- New data source → extend `data_loader.py`; keep the schema validator in
  sync.
