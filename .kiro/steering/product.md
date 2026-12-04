# Product Steering — CloudSaver AI

## What the product is
CloudSaver AI is an AWS cost optimization dashboard. It ingests a resource
inventory (CSV), detects wasted spend, and turns findings into prioritized,
plain-English recommendations with simulated savings, a constraint-aware
optimizer, and an exportable executive summary. It is a hackathon-grade MVP
that runs entirely in demo mode.

## Target users
- Cloud financial analysts / FinOps practitioners who need to justify savings
  to management.
- Engineering managers who want a low-risk, phased action plan rather than a
  raw list of findings.

## Core value propositions
1. **Detection**: idle EC2, oversized RDS, unused EBS, and S3 lifecycle/tiering
   opportunities from simple telemetry (CPU, connections, IOPS, last access,
   size, cost).
2. **Simulation**: select recommendations and see monthly/annual savings and
   new spend before acting.
3. **Constraint-aware optimization**: honor a savings target, a risk appetite,
   and a production-exclusion rule; never double-count savings on the same
   resource.
4. **Communication**: plain-English explanations (rule-based offline; optional
  Amazon Bedrock with Claude Haiku) and a Markdown executive summary for
  management approval.

## Product boundaries (MVP scope)
- Read-only: never list, modify, or delete real AWS resources. The only input
  is local CSV data.
- Demo mode with realistic sample data must work with zero AWS credentials.
- Bedrock explanations are optional and must degrade gracefully to clearly
  labelled rule-based explanations.
- Four finding types only (Idle EC2, Oversized RDS, Unused EBS, S3 Lifecycle
  Opportunity). New types are post-MVP.

## Non-goals / future direction
- Live AWS API ingestion (Cost Explorer, CloudWatch, Resource Groups).
- Multi-account or organization-wide rollups.
- RI/Savings Plan purchase recommendations.
- Auth, multi-tenancy, or persistence beyond the session.

## Success criteria
- A first-time user reaches an actionable, exported recommendation list and
  executive summary within 5 minutes, without credentials.
- Savings math is conservative and auditable: every estimate maps to a
  documented rate or percentage (see README rule table).
- The optimizer explains *why* a target is not met, not just that it failed.

## Voice and framing
Findings are framed as reversible, staged actions (snapshot first, phase by
risk). The tone is a FinOps colleague: specific numbers, named resources,
plain verbs, no fear language.
