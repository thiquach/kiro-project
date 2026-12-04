# CloudSaver AI 💰

Hackathon-ready AWS cost optimization dashboard built with Python, Streamlit, Pandas, and Plotly.

## What it does

- Shows monthly AWS spend, potential savings, annualized savings, and finding count.
- Detects optimization opportunities from telemetry: idle EC2 instances, oversized RDS
  databases, unused EBS volumes, and S3 lifecycle/tiering opportunities.
- Interactive charts: spend by service, spend trend, current vs. optimized simulation,
  and savings breakdown by finding type.
- Lets you select recommendations and see simulated monthly and annual savings.
- Plain-English explanations per finding: rule-based by default, or via Amazon Bedrock
  (Claude Haiku) when AWS credentials are available. The Bedrock toggle gracefully
  falls back to clearly labelled rule-based explanations.
- Runs fully in demo mode with sample data; no AWS account, credentials, or real
  resources are touched.
- Exports all recommendations as CSV.

## Quick start

```bash
cd cloudsaver-ai
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints (default `http://localhost:8501`).

## Optional: Amazon Bedrock explanations

If you have AWS credentials configured locally (`aws configure` or environment variables)
and Bedrock model access enabled:

1. In the app, switch "Explanation engine" to **Amazon Bedrock**.
2. Explanations are generated with Claude Haiku via boto3.

Without credentials the app stays in demo mode with rule-based explanations labelled as such.

## Rule engine (finding thresholds)

| Finding | Trigger | Savings estimate |
|---|---|---|
| Idle EC2 | CPU < 5% and 0 connections | 90% of instance cost (EBS remains) |
| Oversized RDS | CPU < 20% and < 5 connections | 45% of DB cost (one class down) |
| Unused EBS | < 100 IOPS and unused > 14 days | $0.08/GB-month |
| S3 lifecycle | No access > 60 days and ≥ 50 GB | 40% of bucket cost (IA tier) |

## Optimization constraints feature

The **Business Constraint-Aware Optimization** section (below the recommendations table) lets you:

| Control | Options | Effect |
|---|---|---|
| Target cost reduction | 5–60% (slider) | Minimum monthly savings to reach |
| Risk appetite | Conservative / Balanced / Aggressive | Controls which finding types are eligible |
| Exclude production resources | Checkbox | Removes anything tagged `environment=prod` or with "prod" in the resource ID |

The optimizer picks the highest-saving eligible recommendations greedily until the target is met. Overlapping findings for the same resource are deduplicated — no double-counting.

If the target cannot be met, the app explains exactly why (which types are blocked by risk appetite, how many production findings were excluded) and suggests what to change.

Risk appetite / eligible types:

| Appetite | Eligible finding types |
|---|---|
| Conservative | S3 Lifecycle, Unused EBS |
| Balanced | + Idle EC2 |
| Aggressive | + Oversized RDS |

Phased action plan:
- Phase 1 (weeks 1–2): S3 lifecycle rules + EBS cleanup (lowest risk)
- Phase 2 (weeks 3–4): Idle EC2 stops (reversible via snapshot)
- Phase 3 (month 2): RDS right-sizing (requires maintenance window)

Click **Generate Executive Summary** to produce a Markdown brief for management approval, downloadable as `.md`.

```bash
pytest tests/ -v
```

## Safety

The app reads only local CSV data. It never calls AWS APIs to list, modify, or delete
real resources.
