# CloudSaver AI - A Kiro Project

**Built for Kiroween Hackathon 2026** | Category: *Costume Contest*

CloudSaver AI is a web application built with Python, Streamlit, Pandas, and Plotly. It is an intelligent cloud optimization tool designed to help users monitor, analyze, and reduce cloud infrastructure costs.

## 📁 Tech Stack

* **IDE / Spec-Driven Development:** Kiro IDE
* **Language:** Python 3.9+
* **Web Framework:** Streamlit
* **Data Processing:** Pandas
* **Data Visualization:** Plotly

## 📁 Key Features

* **Spend & Savings Overview:** Displays current monthly AWS spend alongside total potential savings.
* **Automated Resource Audits:** Identifies idle EC2 instances, oversized RDS databases, unused EBS volumes, and S3 storage optimization opportunities.
* **Interactive Savings Simulator:** Select prioritized recommendations to calculate real-time monthly and annual cost reductions.
* **AI & Rule-Based Explanations:** Uses **Amazon Bedrock (`boto3`)** to explain recommendations in plain English, automatically falling back to rule-based explanations when AWS credentials are unavailable.
* **Credential-Free Demo Mode & CSV Export:** Explore full functionality out of the box using sample data and export recommendations as a CSV report.

## 📁 Repository Structure

```text
kiro-project/
├── .kiro/                 # Kiro specs, steering documents, and agent hooks
├── cloudsaver-ai/         # Main application source code & detailed README
│   └── README.md          # Full setup, architecture, and usage guide
├── LICENSE                # Open-source license
└── README.md              # Repository overview (you are here)
```

## 📁 Quick Start

1. Prerequisites

* **Python 3.9+** installed on your machine
* **Git** installed
* **AWS Credentials** / Account ID (configured locally if connecting to live AWS data)

2. Clone the Repository

bash
* **git clone https://github.com/thiquach/kiro-project.git**
* **cd kiro-project**

3. Create and Activate a Virtual Environment

Windows (PowerShell):
powershell
* **python -m venv .venv**
* ** .\.venv\Scripts\Activate.ps1**

(If PowerShell blocks script execution, run Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser once first).

macOS / Linux:
bash
* **python3 -m venv .venv**
* **source .venv/bin/activate**

4. Install Dependencies

bash
* **pip install -r requirements.txt**

5. Configure Local Environment Variables

* **Create a .env file in the root directory (or inside cloudsaver-ai/ depending on your local setup) 
to store your AWS configuration safely—this file is ignored by Git:
env**
* **AWS_ACCOUNT_ID=your_12_digit_account_id**
* **AWS_DEFAULT_REGION=ap-southeast-2**

6. Run the Streamlit App

bash
* **cd cloudsaver-ai**
* **streamlit run app.py**

* **Once running, open your browser to http://localhost:8501**

## 📁 How Kiro IDE Was Used

Kiro IDE acted as an AI solutions architect and full-stack pair programmer to rapidly build **CloudSaver AI**:

* **Rapid Scaffolding:** Generated a modular **Python, Streamlit, Pandas, and Plotly** architecture separating cost analysis, sample data, and UI components.
* **Optimization & Savings Engine:** Built detection rules for idle EC2s, oversized RDS instances, unused EBS volumes, and S3 savings, paired with a monthly/annual savings simulator.
* **Bedrock & Demo Fallback:** Implemented **Amazon Bedrock (`boto3`)** plain-English explanations with automatic fallback to rule-based insights and credential-free demo mode.
* **Charts & Export:** Accelerated development of interactive Plotly cost visualizations, prioritized recommendation tables, and CSV export.

## 📁 License

This project is licensed under the Apache License 2.0 — see the LICENSE.md file for details.
