
# Signal Stack — Project Documentation

## 1. Project Overview

Signal Stack is a company intelligence and executive briefing application. It helps users organize company information, research public websites, monitor selected intelligence sources and prepare structured reports.

## 2. Project Objectives

- Build a company intelligence workspace.
- Collect information from approved public sources.
- Organize sources into intelligence categories.
- Record company-specific interview answers.
- Track website changes over time.
- Present collected evidence in a central feed.
- Generate executive intelligence reports.

## 3. Application Modules

### Company Setup
Allows users to configure companies and their website information.

### Company Research
Uses website crawling and text extraction to collect publicly accessible company website pages. The process respects robots.txt and does not bypass access restrictions.

### Company Interview
Presents a 10-question company interview. Answers are stored for later use. Keyword-based follow-up questions support additional clarification.

### Signal Stack
Allows users to add, categorize, approve and manage intelligence sources.

Categories:
- Customers
- Competitors
- Market
- Internal

### Source Monitoring
Checks approved sources, compares page content using SHA-256 hashes and records whether a check found new content, unchanged content or a failure.

### Signal Feed
Displays collected evidence, source information and monitoring history.

### Intelligence Reports
Generates a Monday Morning Intelligence Brief containing:

- Collected public-source evidence
- Potential business opportunities
- Potential business risks
- Company interview profile
- Monitoring performance
- Intelligence gaps
- Recommended actions

Potential opportunities and risks are identified using keyword-based rules and require human verification.

### PDF Export
Exports the generated intelligence brief as a PDF report.

## 4. Technology Architecture

- Frontend: Streamlit
- Programming language: Python
- Database: SQLite
- Database interaction: SQLAlchemy
- HTTP requests: Requests
- HTML parsing: BeautifulSoup
- Text extraction: Trafilatura
- PDF generation: ReportLab

## 5. Data Workflow

1. Configure a company.
2. Research its public website.
3. Save company interview answers.
4. Add intelligence sources.
5. Assign categories and inclusion reasons.
6. Approve sources.
7. Run source monitoring.
8. Store evidence and monitoring history.
9. Review the Signal Feed.
10. Generate and export the executive brief.

## 6. Database

The application uses SQLite for local data storage. Database records include company information, research pages, interview answers, intelligence sources, collected signals and monitoring checks.

The local database is excluded from Git using .gitignore.

## 7. Responsible Monitoring

The application checks robots.txt before accessing websites. It does not bypass blocked pages or access restrictions. Failed checks are recorded rather than treated as successful evidence.

## 8. Current Development Status

At the latest development check:

- Configured companies: 3
- Approved MeetUniversity sources: 44
- Company interview records: 10
- Collected evidence records: 31
- Assignment evidence target: 30

The evidence target is not yet complete.

Manual monitoring is available in the app. Automatic weekly monitoring is configured through a macOS LaunchAgent, which requires the Mac to be awake and the user logged in. A monthly source-health audit is implemented and configured through a macOS LaunchAgent to run on the first day of each month at 9:30 AM.

## 9. Known Limitations

- Some websites block automated requests or return errors.
- Evidence collection depends on website accessibility and content changes.
- Keyword-based opportunity and risk detection can produce false positives.
- External market evidence is not necessarily a verified fact about the selected company.
- Automatic scheduled monitoring is not implemented.
- The local SQLite database is not included in the public repository.

## 10. Future Improvements

- Add a cross-platform scheduler; current automatic scheduling uses macOS LaunchAgents.
- Improve relevance filtering and evidence classification.
- Improve evidence verification and duplicate handling.
- Introduce AI-assisted analysis with clear source citations.
- Improve deployment and multi-user support.
