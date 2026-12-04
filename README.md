
# CloudSaver AI - A Kiro Project

CloudSaver AI is a web application built with Python, Streamlit, Pandas, and Plotly during the Kiroween Hackathon 2026.
It analyzes and visualizes cloud cost optimization insights through an interactive dashboard.

Tech Stack

• IDE / Spec-Driven Development: Kiro IDE
• Language: Python 3.9+
• Web Framework: Streamlit
• Data Processing: Pandas
• Data Visualization: Plotly

Project Structure

Show Code
Download diagram SVG

Getting Started (Local Setup)

1. Prerequisites

• Python 3.9+ installed on your machine
• Git installed
• AWS Credentials / Account ID (configured locally if connecting to live AWS data)

2. Clone the Repository

bash
git clone https://github.com/thiquach/kiro-project.git
cd kiro-project

3. Create and Activate a Virtual Environment

Windows (PowerShell):
powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

(If PowerShell blocks script execution, run Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser once first).

macOS / Linux:
bash
python3 -m venv .venv
source .venv/bin/activate

4. Install Dependencies

bash
pip install -r requirements.txt

5. Configure Local Environment Variables

Create a .env file in the root directory (or inside cloudsaver-ai/ depending on your local setup) to store your AWS configuration safely—this file is ignored by Git:
env
AWS_ACCOUNT_ID=your_12_digit_account_id
AWS_DEFAULT_REGION=ap-southeast-2

6. Run the Streamlit App

bash
cd cloudsaver-ai
streamlit run app.py
Use code with caution.
Once running, open your browser to http://localhost:8501.

Collaborating with Kiro IDE

This project includes a .kiro/ directory containing project specs and steering guidelines. When opening the repository in Kiro IDE:
1. Open the root kiro-project folder (File > Open Folder).
2. Select the .venv Python interpreter (Ctrl + Shift + P -> Python: Select Interpreter).
3. Review the active specifications in the Kiro Specs panel before making changes.

License

This project is licensed under the Apache License 2.0 — see the LICENSE.md file for details.

