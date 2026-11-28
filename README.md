
# Signal Stack
## Company Intelligence & Executive Briefing Engine

Signal Stack is a Streamlit-based company intelligence platform designed to collect public-source information, organize intelligence sources, monitor approved websites, and generate executive briefing reports.

## Features

- Company registration and workspace management
- Company website research and page extraction
- 10-question company intelligence interview
- Intelligence source management
- Source categorization: Customers, Competitors, Market and Internal
- Source approval and monitoring
- Website change detection using SHA-256 hashing
- Evidence collection with source URLs and timestamps
- Monitoring history
- Monday Morning Intelligence Brief
- PDF report export

## Technology Stack

- Python
- Streamlit
- SQLite
- SQLAlchemy
- Requests
- BeautifulSoup
- Trafilatura
- ReportLab

## Installation

Clone the repository:

```bash
git clone https://github.com/Muneer-18-AQ/Signal-Stack.git
cd Signal-Stack
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Open the local URL displayed in Terminal, usually http://localhost:8501.

## Application Workflow

1. Configure a company.
2. Research its public website.
3. Complete the company interview.
4. Add and approve intelligence sources.
5. Run source monitoring.
6. Review collected evidence and monitoring history.
7. Generate and export the intelligence brief.

## Responsible Data Collection

The application checks robots.txt before crawling or monitoring websites. It does not attempt to bypass access restrictions. Blocked websites may produce failed monitoring checks.

## Current Development Status

- Configured companies: 3
- Approved MeetUniversity sources: 44
- Interview records: 10
- Collected evidence records: 31
- Assignment evidence target: 30

The project has collected 31 evidence records, exceeding the target of 30. Manual monitoring is available in the app, and automatic weekly monitoring is configured through a macOS LaunchAgent. The Mac must be awake and the user logged in for scheduled runs. A monthly source-health audit is implemented and configured through a macOS LaunchAgent to run on the first day of each month at 9:30 AM.

## GitHub Repository

https://github.com/Muneer-18-AQ/Signal-Stack
