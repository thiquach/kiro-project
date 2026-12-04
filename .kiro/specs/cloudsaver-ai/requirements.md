# Feature Requirements: CloudSaver AI

## Requirement 1: Cost Overview & Resource Audits
- **User Story:** As an AWS user, I want to see my monthly AWS spend and detected optimization opportunities across EC2, RDS, EBS, and S3 so I can quickly spot wasted budget.
- **Acceptance Criteria:**
  1. Dashboard displays current monthly AWS spend and total potential savings KPIs.
  2. Analyzer detects idle EC2 instances, oversized RDS databases, unused EBS volumes, and S3 optimization opportunities from sample or live data.

## Requirement 2: Interactive Charts & Savings Simulator
- **User Story:** As a decision-maker, I want interactive charts and a recommendation selector so I can model monthly and annual savings before making infrastructure changes.
- **Acceptance Criteria:**
  1. Interactive Plotly charts visualize cost breakdown by AWS service and potential savings.
  2. Users can select or deselect prioritized recommendations to dynamically calculate monthly and annual savings.

## Requirement 3: Plain-English Explanations, Demo Mode & CSV Export
- **User Story:** As a user without active AWS credentials, I want to explore the app in demo mode, read clear explanations, and export recommendations as a CSV report.
- **Acceptance Criteria:**
  1. Application integrates Amazon Bedrock via `boto3` to generate plain-English explanations when credentials are present.
  2. Application falls back to clearly labeled rule-based explanations and supports credential-free demo mode when AWS credentials are unavailable.
  3. Users can download prioritized recommendations as a CSV file.
