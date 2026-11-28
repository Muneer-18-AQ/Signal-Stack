
# Signal Stack — Technical Project Documentation

## 1. Project Overview

Signal Stack is a Company Intelligence and Executive Briefing Engine. It helps users organize company information, research public websites, monitor selected intelligence sources, collect evidence and generate structured executive reports.

The application provides a centralized workflow for company setup, research, company interviews, intelligence source management, monitoring and reporting.

## 2. Project Objectives

- Create a company intelligence workspace.
- Research publicly accessible company websites.
- Organize intelligence sources into relevant categories.
- Capture company-specific information through a structured interview.
- Monitor approved sources for content changes.
- Maintain evidence and monitoring history.
- Generate executive intelligence briefs.

## 3. System Architecture and Technology

| Component | Technology |
|---|---|
| Application interface | Streamlit |
| Programming language | Python |
| Database | SQLite |
| Database operations | SQLAlchemy |
| HTTP requests | Requests |
| HTML parsing | BeautifulSoup |
| Content extraction | Trafilatura |
| PDF generation | ReportLab |
| Change detection | SHA-256 hashing |
| Version control | Git and GitHub |
| Local task scheduling | macOS LaunchAgents |

The application uses a modular Python structure. The Streamlit interface connects to the database and supporting modules for research, source monitoring and report generation.

## 4. Application Modules

### 4.1 Company Setup

Users can register companies and provide their website and industry information. Company records are stored in SQLite.

### 4.2 Company Research

The research module retrieves publicly accessible pages from a company's website. It uses HTTP requests, HTML parsing and text extraction to collect relevant information.

The crawler checks robots.txt and respects published crawling restrictions. It does not bypass blocked pages or access controls.

### 4.3 Company Interview

The application provides a structured 10-question interview to capture company-specific information.

Users can answer questions individually, review or edit answers, navigate between questions and skip confidential questions. Keyword-based follow-up questions provide additional clarification.

### 4.4 Signal Stack

Users can add, categorize, approve and manage intelligence sources.

The four categories are:
- Customers
- Competitors
- Market
- Internal

Users provide inclusion reasons when organizing sources. Source selection and approval are user-controlled rather than based on an automated ranking model.

### 4.5 Source Monitoring

The monitoring module checks approved sources and extracts page content. SHA-256 hashes are used to identify content changes.

Monitoring outcomes are recorded as:
- New Record
- Unchanged
- Failed

New content is stored as evidence, with duplicate detection based on source and content hash. Monitoring history records the outcome and check time.

### 4.6 Signal Feed

The Signal Feed provides a central view of collected evidence, including source information, category, page URL, extracted content and collection timestamps.

### 4.7 Intelligence Reports

The Reports module generates a structured Monday Morning Intelligence Brief containing:

- Collected public-source evidence
- Potential business opportunities
- Potential business risks
- Company interview profile
- Monitoring performance
- Intelligence gaps
- Recommended actions

Opportunity and risk identification uses keyword-based rules. These results are preliminary interpretations and require human verification. Public-source evidence is not automatically treated as a verified fact about the selected company.

### 4.8 PDF Export

Users can export generated intelligence briefs as PDF reports for sharing and documentation.

## 5. Data Workflow

1. Register a company and its website.
2. Research publicly accessible company pages.
3. Complete the company interview.
4. Add relevant intelligence sources.
5. Assign categories and inclusion reasons.
6. Approve sources for monitoring.
7. Run monitoring checks.
8. Store new evidence and monitoring history.
9. Review collected information in the Signal Feed.
10. Generate and export the executive intelligence brief.

## 6. Database Design

SQLite provides local persistent storage. SQLAlchemy is used for database operations.

The database maintains records for:
- Companies
- Research pages
- Interview questions and answers
- Intelligence sources
- Collected signals
- Monitoring checks

The database file is excluded from the public Git repository through `.gitignore`. Users create their own database when setting up the application locally.

## 7. Monitoring and Scheduling

Manual monitoring can be started from the application.

Two local automatic schedules have also been configured using macOS LaunchAgents:

- Weekly monitoring: Monday at 9:00 AM.
- Monthly source-health audit: First day of the month at 9:30 AM.

The monitoring script checks approved sources, records outcomes and avoids storing duplicate evidence based on content hashes. The monthly audit generates a CSV summary of source-check health.

These schedules require the Mac to be awake and the user to be logged in. The LaunchAgents have been loaded, but their first automatic scheduled executions have not yet been verified.

## 8. Current Development Status

At the latest development check:

- Configured companies: 3
- Approved MeetUniversity sources: 46
- Collected evidence records: 31
- Evidence target: 30 records
- Company interview: 10 questions completed for MeetUniversity
- Weekly monitoring schedule: Configured
- Monthly source-health audit: Configured

The evidence target has been achieved. Source accessibility varies, and some monitoring checks fail because external websites restrict or do not respond to automated requests.

## 9. Responsible Data Collection and Reliability

- The crawler checks robots.txt before accessing websites.
- Blocked pages and access restrictions are not bypassed.
- Failed monitoring attempts are recorded separately from successful checks.
- Content hashes help identify changes and prevent duplicate evidence.
- Source URLs and timestamps support evidence traceability.
- Keyword-based analysis is treated as preliminary and requires human review.

## 10. Known Limitations and Future Improvements

Current limitations include:
- Some websites block automated requests or return errors.
- Evidence collection depends on external website availability and content changes.
- Keyword-based opportunity and risk detection may produce false positives.
- Source selection and approval require user involvement.
- Analysis does not currently use a paid large language model API.
- Automatic scheduling is currently configured for macOS rather than cross-platform deployment.
- The application runs locally and has not been publicly deployed.
- Multi-user authentication and production hosting require further development.

Future improvements include:
- Cross-platform scheduled monitoring.
- More advanced source relevance and reliability scoring.
- Improved evidence classification and verification.
- AI-assisted analysis with source citations.
- Production deployment and multi-user support.

## 11. Conclusion

Signal Stack demonstrates an end-to-end company intelligence workflow combining public website research, structured company interviews, source management, change monitoring, evidence collection and executive reporting. It uses open-source technologies and local scheduling to provide a low-cost working prototype.