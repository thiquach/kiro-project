# CloudSaver AI — Requirements

## Overview
CloudSaver AI is an AWS cost optimization dashboard (hackathon MVP). It loads
a local resource inventory, detects waste with a rule engine, and helps a
FinOps user select, simulate, optimize under constraints, and communicate a
savings plan. It runs fully in demo mode with sample data and never touches
real AWS resources.

## Functional requirements

### R1 — Spend visibility
- R1.1 Show KPI header: monthly AWS spend, potential monthly savings (with
  % of spend), annualized savings, finding count.
- R1.2 Show monthly spend by service as a bar chart.
- R1.3 Show a 6-month spend trend (derived from demo data; placeholder for
  real history).

### R2 — Finding detection (rule engine)
Thresholds and savings rates are named constants in `recommendations.py`:
- R2.1 **Idle EC2**: service EC2, `cpu_util < 5`, `connection_count == 0`.
  Savings = 90% of monthly cost (EBS/root volume remains).
- R2.2 **Oversized RDS**: service RDS, `cpu_util < 20`, `connection_count < 5`.
  Savings = 45% of monthly cost (one class down).
- R2.3 **Unused EBS**: service EBS, `iops < 100`, `last_access_days > 14`.
  Savings = `size_gb × $0.08/GB-month`.
- R2.4 **S3 Lifecycle Opportunity**: service S3, `last_access_days > 60`,
  `size_gb ≥ 50`. Savings = 40% of monthly cost (IA tier).
- R2.5 Each finding carries: resource_id, service, type, reason (plain
  English), savings_monthly, action.
- R2.6 Priority (Low/Medium/High) derived from savings ($<100 / <$500 / ≥$500),
  assigned in the UI layer.

### R3 — Recommendations table
- R3.1 Sort by priority, then savings descending.
- R3.2 Display columns: resource_id, service, type, priority, reason,
  savings_monthly.

### R4 — Selection and simulation
- R4.1 Multi-select findings (default: top 3 by savings).
- R4.2 Show selected monthly savings, annual savings, new monthly spend.
- R4.3 Current vs. optimized bar chart; savings by finding type pie chart.

### R5 — Explanations
- R5.1 Rule-based, offline, templated per finding type — the default engine.
- R5.2 Optional Amazon Bedrock mode (Claude Haiku via boto3) when AWS
  credentials are available.
- R5.3 On Bedrock failure, show a labelled warning and fall back to the
  rule-based explanation. Demo must never break.

### R6 — Demo mode
- R6.1 Run end-to-end with zero AWS credentials using `sample_data.csv`
  (26 resources across EC2, RDS, EBS, S3, Lambda, CloudFront, Route53).
- R6.2 `load_resources` validates the required column set and raises
  `ValueError` on missing columns.

### R7 — Export
- R7.1 Download all recommendations as CSV.
- R7.2 Download the executive summary as Markdown.

### R8 — Constraint-aware optimization
- R8.1 Inputs: target cost reduction (5–60% slider), risk appetite
  (Conservative / Balanced / Aggressive), exclude production resources
  (checkbox, default on).
- R8.2 Risk appetite gates finding types:
  Conservative → S3 Lifecycle, Unused EBS; Balanced → +Idle EC2;
  Aggressive → +Oversized RDS.
- R8.3 Production exclusion removes resources tagged `environment=prod`
  or with "prod" in the resource ID.
- R8.4 Greedy selection: highest-savings eligible findings first until the
  target is met; deduplicate per resource; cap per-resource savings at its
  monthly cost.
- R8.5 Report: projected spend, annual savings, target achievement %,
  required savings.
- R8.6 If the target is not met, explain exactly why: gap in $/mo, findings
  blocked by risk appetite (count + $), findings blocked as production
  (count + $), and suggested remedies.
- R8.7 Show implementation risks per selected finding type and a phased
  action plan (Phase 1: S3 + EBS, Phase 2: idle EC2, Phase 3: RDS
  right-sizing).
- R8.8 Executive summary (Markdown) generated on demand, covering spend,
  target, savings, plan, risks, notes.

## Non-functional requirements
- N1 **Safety**: no AWS API calls that list, modify, or delete real
  resources. boto3 only for opt-in Bedrock text generation.
- N2 **Offline-first**: all core features work without network.
- N3 **Auditable math**: every savings estimate maps to a constant
  documented in code and README.
- N4 **Test coverage**: unit tests for every finding rule and optimizer
  behavior (risk gating, prod exclusion, feasibility messaging).
- N5 Runs on Windows/PowerShell; venv at workspace root; requirements live
  in `cloudsaver-ai/requirements.txt`.

## Out of scope
Live AWS ingestion, multi-account rollups, RI/Savings Plan recommendations,
auth/persistence, additional finding types.
