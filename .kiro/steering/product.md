# Product Overview: CloudSaver AI

CloudSaver AI is an interactive AWS cost optimization dashboard built for Kiroween 2026. It helps cloud engineers, FinOps teams, and startup founders identify wasted AWS spend, simulate savings, and understand optimization actions in plain English.

## Core Capabilities
- **Spend & Savings Summary:** Displays monthly AWS spend alongside total potential monthly and annual savings.
- **Resource Optimization Detection:** Identifies idle EC2 instances, oversized RDS databases, unused EBS volumes, and S3 storage tiering opportunities.
- **Interactive Savings Simulator:** Allows users to select specific recommendations and preview real-time monthly and annual cost reductions.
- **Dual-Mode Explanations:** Integrates Amazon Bedrock (`boto3`) for plain-English explanations, with automatic fallback to clearly labeled rule-based explanations when AWS credentials are unavailable.
- **Credential-Free Demo Mode & Export:** Runs out of the box using realistic sample AWS data and exports prioritized recommendations to CSV.
