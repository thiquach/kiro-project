# Technology Stack & Architecture

## Core Stack
- **Language:** Python 3.10+
- **Frontend & App Framework:** Streamlit
- **Data Processing:** Pandas
- **Data Visualization:** Plotly
- **Cloud & AI Integration:** AWS SDK for Python (`boto3`) with Amazon Bedrock

## Architectural Guidelines
- **Separation of Concerns:** Keep data generation, cost-optimization detection rules, AI/rule-based explanation logic, and Streamlit UI rendering modular inside `cloudsaver-ai/`.
- **Resilience & Offline Fallback:** Never block the dashboard if AWS credentials or Bedrock access are missing; automatically fall back to demo mode and rule-based explanations.
- **Interactive State:** Use Streamlit session state cleanly so users can toggle recommendations and dynamically recalculate simulated savings without losing filter context.
