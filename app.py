import streamlit as st
from modules.report_export import create_pdf
from datetime import datetime, timezone

from database import (
    SessionLocal,
    Company,
    ResearchPage,
    InterviewAnswer,
    Source,
    Signal,
    MonitoringCheck,
    create_database
)

from modules.source_monitor import check_source
import hashlib
import time

from modules.company_research import research_company


# --------------------------------------------------
# DATABASE AND PAGE CONFIGURATION
# --------------------------------------------------

create_database()

st.set_page_config(
    page_title="Signal Stack",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Signal Stack")
st.subheader("Company Intelligence & Executive Briefing Engine")

st.divider()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Company Setup",
        "Research",
        "Company Interview",
        "Signal Stack",
        "Signal Feed",
        "Reports",
        "Settings"
    ]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------


if page == "Dashboard":

    st.header("Dashboard")
    st.write("Welcome to your Company Intelligence Workspace.")

    db = SessionLocal()

    try:
        companies = db.query(Company).all()
        research_count = db.query(ResearchPage).count()
        interview_count = db.query(InterviewAnswer).count()
        source_count = db.query(Source).count()
        approved_count = db.query(Source).filter(
            Source.is_approved == 1
        ).count()
        signal_count = db.query(Signal).count()
        monitoring_count = db.query(MonitoringCheck).count()
        failed_count = db.query(MonitoringCheck).filter(
            MonitoringCheck.status == "Failed"
        ).count()

        st.subheader("Platform Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Companies", len(companies))
        col2.metric("Research Pages", research_count)
        col3.metric("Intelligence Sources", source_count)
        col4.metric("Approved Sources", approved_count)

        st.divider()
        st.subheader("Intelligence Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Evidence Records", signal_count)
        col2.metric("Interview Records", interview_count)
        col3.metric("Monitoring Checks", monitoring_count)
        col4.metric("Failed Checks", failed_count)

        st.divider()
        st.subheader("Configured Companies")

        if companies:
            for company in companies:

                company_sources = db.query(Source).filter(
                    Source.company_id == company.id
                ).count()

                company_signals = db.query(Signal).filter(
                    Signal.company_id == company.id
                ).count()

                company_checks = db.query(MonitoringCheck).filter(
                    MonitoringCheck.company_id == company.id
                ).count()

                with st.expander(company.name):

                    st.write("Website:", company.website)
                    st.write("Industry:", company.industry or "Not specified")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Sources", company_sources)
                    col2.metric("Evidence", company_signals)
                    col3.metric("Monitoring Checks", company_checks)

        else:
            st.info("Start by adding a company in Company Setup.")

        st.divider()
        st.subheader("Project Progress")

        st.write("Assignment evidence target: 30 genuine records")

        progress_value = min(signal_count / 30, 1.0)

        st.progress(progress_value)

        st.caption(
            f"{signal_count}/30 genuine evidence records collected"
        )

        if signal_count >= 30:
            st.success("Evidence record target reached!")
        else:
            st.info(
                f"{30 - signal_count} more genuine records needed."
            )

    except Exception as error:
        st.error(f"Dashboard error: {error}")

    finally:
        db.close()


# --------------------------------------------------
# COMPANY SETUP
# --------------------------------------------------

elif page == "Company Setup":

    st.header("Company Setup")
    st.write("Add a company to your intelligence workspace.")

    with st.form("company_setup_form"):

        name = st.text_input("Company Name")
        website = st.text_input("Company Website")
        industry = st.text_input("Industry")

        submit = st.form_submit_button("Save Company")

        if submit:

            if not name.strip() or not website.strip():
                st.error("Company name and website are required.")

            else:
                if not website.startswith(("http://", "https://")):
                    website = "https://" + website

                db = SessionLocal()

                try:
                    existing = db.query(Company).filter(
                        Company.website == website.strip()
                    ).first()

                    if existing:
                        existing.name = name.strip()
                        existing.industry = industry.strip()

                        st.success("Company updated successfully!")

                    else:
                        company = Company(
                            name=name.strip(),
                            website=website.strip(),
                            industry=industry.strip()
                        )

                        db.add(company)
                        st.success("Company saved successfully!")

                    db.commit()

                except Exception as error:
                    db.rollback()
                    st.error(f"Could not save company: {error}")

                finally:
                    db.close()

    st.divider()
    st.subheader("Saved Companies")

    db = SessionLocal()

    try:
        companies = db.query(Company).all()

        for company in companies:
            with st.expander(company.name):
                st.write("Website:", company.website)
                st.write("Industry:", company.industry or "Not specified")

    finally:
        db.close()


# --------------------------------------------------
# COMPANY RESEARCH
# --------------------------------------------------

elif page == "Research":

    st.header("Company Research")
    st.write("Research company websites and save extracted information.")

    db = SessionLocal()

    try:

        companies = db.query(Company).all()

        if not companies:
            st.info("Please add a company in Company Setup first.")

        else:

            selected_company = st.selectbox(
                "Select a company",
                companies,
                format_func=lambda company: company.name,
                key="research_company"
            )

            if st.button("Research Website"):

                with st.spinner("Researching company website..."):

                    research = research_company(
                        selected_company.website
                    )

                if research["errors"]:

                    for error in research["errors"]:
                        st.error(error)

                else:

                    saved_count = 0

                    for source in research["source_pages"]:

                        existing_page = db.query(ResearchPage).filter(
                            ResearchPage.company_id == selected_company.id,
                            ResearchPage.url == source["url"]
                        ).first()

                        if existing_page:

                            existing_page.title = source["title"]
                            existing_page.content = source["content"]
                            existing_page.researched_at = datetime.now(
                                timezone.utc
                            )

                        else:

                            new_page = ResearchPage(
                                company_id=selected_company.id,
                                title=source["title"],
                                url=source["url"],
                                content=source["content"]
                            )

                            db.add(new_page)

                        saved_count += 1

                    db.commit()

                    st.success(
                        f"Research completed! {saved_count} pages saved."
                    )

                    if research.get("warnings"):
                        for warning in research["warnings"]:
                            st.warning(warning)

            st.divider()
            st.subheader("Saved Research")

            saved_pages = db.query(ResearchPage).filter(
                ResearchPage.company_id == selected_company.id
            ).all()

            if saved_pages:

                for saved_page in saved_pages:

                    with st.expander(
                        saved_page.title or saved_page.url
                    ):

                        st.write("**Source URL:**", saved_page.url)

                        st.write(
                            saved_page.content or "No content extracted."
                        )

                        st.write(
                            "**Researched at:**",
                            saved_page.researched_at
                        )

            else:
                st.info("No research saved for this company yet.")

    except Exception as error:
        st.error(f"Research error: {error}")

    finally:
        db.close()


# --------------------------------------------------
# COMPANY INTELLIGENCE INTERVIEW
# --------------------------------------------------


elif page == "Company Interview":

    st.header("Company Intelligence Interview")

    st.write(
        "Answer 10 questions. Relevant follow-up questions will adapt "
        "to your responses."
    )

    db = SessionLocal()

    try:

        companies = db.query(Company).all()

        if not companies:
            st.warning("Please add a company first.")

        else:

            company = st.selectbox(
                "Select company",
                companies,
                format_func=lambda c: c.name,
                key="interview_company"
            )

            industry = (company.industry or "").lower()

            if any(
                word in industry
                for word in ["education", "edtech", "university"]
            ):

                questions = [
                    f"What are the main services offered by {company.name}?",
                    "Which students or customer segments are most valuable?",
                    "What problems do students face when choosing universities or courses?",
                    "Which countries or education markets are most important?",
                    "How does the company generate revenue?",
                    "Why do students choose this company instead of other education platforms?",
                    "Which competitors or alternative services matter most?",
                    "What changes in admission policies, visas or international education could affect the business?",
                    "What are the biggest growth priorities for the next 6–12 months?",
                    "Which internal challenges or founder decisions should the intelligence system monitor?"
                ]

            else:

                questions = [
                    f"What are the main products or services offered by {company.name}?",
                    "Who are the company's most valuable customer segments?",
                    "What major problems do these customers want solved?",
                    "Which geographical markets are most important?",
                    "What are the company's main revenue streams?",
                    "Why do customers choose this company over alternatives?",
                    "Which competitors or substitute solutions matter most?",
                    "What industry, technology or regulatory changes could affect the business?",
                    "What are the company's biggest growth priorities for the next 6–12 months?",
                    "Which internal challenges or founder decisions should the intelligence system monitor?"
                ]

            def generate_followup(answer_text):

                answer_lower = answer_text.lower()

                if any(word in answer_lower for word in [
                    "student", "customer", "user", "segment", "audience"
                ]):
                    return (
                        "Can you identify the most important customer "
                        "segment and explain why it matters?"
                    )

                elif any(word in answer_lower for word in [
                    "competitor", "competition", "alternative", "rival"
                ]):
                    return (
                        "What specific strengths or weaknesses distinguish "
                        "the company from these competitors?"
                    )

                elif any(word in answer_lower for word in [
                    "revenue", "price", "pricing", "subscription", "commission"
                ]):
                    return (
                        "Which factors could increase or reduce this "
                        "revenue stream?"
                    )

                elif any(word in answer_lower for word in [
                    "growth", "expand", "expansion", "market", "opportunity"
                ]):
                    return (
                        "What measurable evidence would show that this "
                        "growth opportunity is achievable?"
                    )

                elif any(word in answer_lower for word in [
                    "risk", "challenge", "problem", "difficulty", "issue"
                ]):
                    return (
                        "What would be the business impact if this "
                        "challenge becomes more serious?"
                    )

                elif any(word in answer_lower for word in [
                    "visa", "policy", "admission", "regulation", "government"
                ]):
                    return (
                        "Which specific policy or regulatory change "
                        "should the company monitor?"
                    )

                elif any(word in answer_lower for word in [
                    "technology", "software", "platform", "automation", "ai"
                ]):
                    return (
                        "How could this technology improve the company's "
                        "services or operations?"
                    )

                else:
                    return (
                        "Can you provide a specific example or supporting "
                        "evidence for this answer?"
                    )

            saved_answers = db.query(InterviewAnswer).filter(
                InterviewAnswer.company_id == company.id
            ).all()

            saved_map = {
                item.question_number: item
                for item in saved_answers
            }

            progress = len(saved_map)

            st.progress(progress / 10)

            st.caption(
                f"{progress}/10 questions answered or skipped"
            )

            state_key = f"interview_index_{company.id}"

            if state_key not in st.session_state:
                st.session_state[state_key] = 0

            index = max(
                0,
                min(st.session_state[state_key], 9)
            )

            st.session_state[state_key] = index

            st.subheader(f"Question {index + 1} of 10")

            st.write(questions[index])

            existing = saved_map.get(index + 1)

            previous_answer = ""

            if existing and not existing.is_skipped:
                previous_answer = existing.answer or ""

            answer = st.text_area(
                "Your answer",
                value=previous_answer,
                height=130,
                key=f"answer_{company.id}_{index}"
            )

            followup_response = ""

            if answer.strip() and len(answer.strip()) >= 20:

                followup_question = generate_followup(answer)

                st.info("Adaptive Follow-up Question")

                st.write(followup_question)

                followup_response = st.text_area(
                    "Your follow-up response (optional)",
                    height=100,
                    key=f"followup_{company.id}_{index}"
                )

            if existing and existing.is_skipped:
                st.info("This question was previously skipped.")

            col1, col2, col3 = st.columns(3)

            with col1:

                if st.button(
                    "Previous",
                    disabled=(index == 0)
                ):

                    st.session_state[state_key] -= 1
                    st.rerun()

            with col2:

                if st.button("Save & Next"):

                    if not answer.strip():

                        st.warning(
                            "Please enter an answer or skip the question."
                        )

                    else:

                        final_answer = answer.strip()

                        if followup_response.strip():

                            final_answer += (
                                "\n\nAdaptive Follow-up: "
                                + followup_question
                                + "\nFollow-up Response: "
                                + followup_response.strip()
                            )

                        record = db.query(InterviewAnswer).filter(
                            InterviewAnswer.company_id == company.id,
                            InterviewAnswer.question_number == index + 1
                        ).first()

                        if record:

                            record.question = questions[index]
                            record.answer = final_answer
                            record.is_skipped = 0

                        else:

                            db.add(
                                InterviewAnswer(
                                    company_id=company.id,
                                    question_number=index + 1,
                                    question=questions[index],
                                    answer=final_answer,
                                    is_skipped=0
                                )
                            )

                        db.commit()

                        if index < 9:
                            st.session_state[state_key] += 1

                        st.rerun()

            with col3:

                if st.button("Skip Confidential"):

                    record = db.query(InterviewAnswer).filter(
                        InterviewAnswer.company_id == company.id,
                        InterviewAnswer.question_number == index + 1
                    ).first()

                    if record:

                        record.question = questions[index]
                        record.answer = ""
                        record.is_skipped = 1

                    else:

                        db.add(
                            InterviewAnswer(
                                company_id=company.id,
                                question_number=index + 1,
                                question=questions[index],
                                answer="",
                                is_skipped=1
                            )
                        )

                    db.commit()

                    if index < 9:
                        st.session_state[state_key] += 1

                    st.rerun()

            st.divider()

            st.subheader("Saved Interview Answers")

            for number in sorted(saved_map):

                record = saved_map[number]

                with st.expander(
                    f"Question {number}: {record.question}"
                ):

                    if record.is_skipped:
                        st.caption("Confidential question skipped.")

                    else:
                        st.write(record.answer)

    except Exception as error:
        st.error(f"Interview error: {error}")

    finally:
        db.close()



# --------------------------------------------------
# SIGNAL STACK
# --------------------------------------------------

elif page == "Signal Stack":

    st.header("Company Signal Stack")
    st.write("Manage and monitor approved intelligence sources.")

    db = SessionLocal()

    try:
        companies = db.query(Company).all()

        if not companies:
            st.info("Add a company first.")

        else:
            company = st.selectbox(
                "Select company",
                companies,
                format_func=lambda c: c.name,
                key="signal_company"
            )

            categories = [
                "Customers",
                "Competitors",
                "Market",
                "Internal"
            ]

            st.subheader("Add Intelligence Source")

            with st.form("add_source_form"):
                source_name = st.text_input("Source Name")
                source_url = st.text_input("Source URL")
                category = st.selectbox(
                    "Intelligence Category",
                    categories
                )
                reason = st.text_area(
                    "Why should this source be monitored?"
                )

                add_source = st.form_submit_button("Add Source")

                if add_source:
                    if not source_name.strip() or not source_url.strip():
                        st.error("Source name and URL are required.")

                    elif not source_url.startswith(("https://", "http://")):
                        st.error("Enter a valid HTTP or HTTPS URL.")

                    elif not reason.strip():
                        st.error("Please explain why this source is relevant.")

                    else:
                        duplicate = db.query(Source).filter(
                            Source.company_id == company.id,
                            Source.url == source_url.strip()
                        ).first()

                        if duplicate:
                            st.warning("This source already exists.")
                        else:
                            db.add(Source(
                                company_id=company.id,
                                name=source_name.strip(),
                                url=source_url.strip(),
                                category=category,
                                reason=reason.strip(),
                                is_approved=0,
                                status="Pending"
                            ))
                            db.commit()
                            st.success("Source added. Approve it before monitoring.")
                            st.rerun()

            st.divider()
            st.subheader("Saved Intelligence Sources")

            selected_category = st.selectbox(
                "Filter by category",
                ["All"] + categories
            )

            query = db.query(Source).filter(
                Source.company_id == company.id
            )

            if selected_category != "All":
                query = query.filter(
                    Source.category == selected_category
                )

            sources = query.order_by(Source.id.desc()).all()

            if not sources:
                st.info("No sources added yet.")

            for source in sources:
                with st.expander(f"{source.name} — {source.category}"):
                    st.write("URL:", source.url)
                    st.write("Reason:", source.reason)
                    st.write(
                        "Approval:",
                        "Approved" if source.is_approved else "Pending"
                    )
                    st.write("Status:", source.status)

                    col1, col2 = st.columns(2)

                    with col1:
                        if not source.is_approved:
                            if st.button(
                                "Approve Source",
                                key=f"approve_{source.id}"
                            ):
                                source.is_approved = 1
                                source.status = "Active"
                                db.commit()
                                st.rerun()

                    with col2:
                        if st.button(
                            "Remove Source",
                            key=f"remove_{source.id}"
                        ):
                            db.delete(source)
                            db.commit()
                            st.rerun()

            st.divider()
            st.subheader("Monitor Approved Sources")

            approved_sources = db.query(Source).filter(
                Source.company_id == company.id,
                Source.is_approved == 1
            ).all()

            if st.button(
                "Monitor Approved Sources",
                disabled=not approved_sources
            ):
                progress = st.progress(0)
                status = st.empty()

                collected = 0
                unchanged = 0
                failed = 0

                for index, source in enumerate(approved_sources):

                    status.write(f"Checking: {source.name}")

                    result = check_source(source.url)

                    history_status = "Failed"
                    history_message = result.get("error", "Check failed")

                    if result["success"]:
                        content_hash = hashlib.sha256(
                            result["content"].encode("utf-8")
                        ).hexdigest()

                        existing = db.query(Signal).filter(
                            Signal.source_id == source.id,
                            Signal.content_hash == content_hash
                        ).first()

                        if existing:
                            unchanged += 1
                            history_status = "Unchanged"
                            history_message = "Content unchanged"

                        else:
                            signal = Signal(
                                company_id=company.id,
                                source_id=source.id,
                                title=result["title"],
                                url=result["url"],
                                category=source.category,
                                evidence_snippet=result["snippet"],
                                content_hash=content_hash
                            )

                            db.add(signal)
                            collected += 1
                            history_status = "New Record"
                            history_message = "New content collected"

                        source.status = "Active"

                    else:
                        failed += 1
                        source.status = "Check Failed"

                    source.last_checked = datetime.now(timezone.utc)

                    db.add(MonitoringCheck(
                        company_id=company.id,
                        source_id=source.id,
                        status=history_status,
                        message=history_message,
                        checked_at=datetime.now(timezone.utc)
                    ))

                    db.commit()

                    progress.progress(
                        (index + 1) / len(approved_sources)
                    )

                    time.sleep(1)

                status.success("Monitoring completed.")

                st.write("New records:", collected)
                st.write("Unchanged sources:", unchanged)
                st.write("Failed checks:", failed)

            st.divider()
            st.subheader("Source Statistics")

            all_sources = db.query(Source).filter(
                Source.company_id == company.id
            ).all()

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Sources", len(all_sources))
            col2.metric(
                "Approved",
                sum(s.is_approved == 1 for s in all_sources)
            )
            col3.metric(
                "Pending",
                sum(s.is_approved == 0 for s in all_sources)
            )

    except Exception as error:
        db.rollback()
        st.error(f"Signal Stack error: {error}")

    finally:
        db.close()


# --------------------------------------------------
# INTELLIGENCE FEED
# --------------------------------------------------

elif page == "Signal Feed":

    st.header("Signal Feed")
    st.write("Collected evidence and monitoring history from approved intelligence sources.")

    db = SessionLocal()

    try:
        companies = db.query(Company).all()

        if not companies:
            st.info("Add a company first.")

        else:
            company = st.selectbox(
                "Select company",
                companies,
                format_func=lambda c: c.name,
                key="feed_company"
            )

            signals = db.query(Signal).filter(
                Signal.company_id == company.id
            ).order_by(Signal.id.desc()).all()

            if not signals:
                st.info("No evidence collected yet. Monitor approved sources first.")

            else:
                st.metric("Collected Evidence Records", len(signals))

                st.subheader("Collected Evidence")

                for signal in signals:

                    source = db.query(Source).filter(
                        Source.id == signal.source_id
                    ).first()

                    collected_time = (
                        signal.collected_at.strftime("%d %b %Y, %I:%M %p")
                        if signal.collected_at
                        else "Not available"
                    )

                    with st.expander(signal.title or "Untitled source"):

                        st.write("**Category:**", signal.category)

                        st.write(
                            "**Source:**",
                            source.name if source else "Unknown"
                        )

                        st.write("**Collected At:**", collected_time)

                        st.write("**Evidence:**")
                        st.write(signal.evidence_snippet)

                        st.write("**Original URL:**", signal.url)

                        st.caption(
                            f"Record ID: {signal.id} | "
                            f"Content fingerprint: {signal.content_hash[:12]}"
                        )

                        st.link_button(
                            "Open Original Source",
                            signal.url
                        )

            # Monitoring history
            st.divider()
            st.subheader("Monitoring History")

            history_records = db.query(MonitoringCheck).filter(
                MonitoringCheck.company_id == company.id
            ).order_by(
                MonitoringCheck.checked_at.desc()
            ).limit(100).all()

            if not history_records:
                st.info(
                    "No monitoring history yet. "
                    "Run Monitor Approved Sources to create history."
                )

            else:
                st.caption(
                    f"Showing the latest {len(history_records)} monitoring checks."
                )

                for record in history_records:

                    source = db.query(Source).filter(
                        Source.id == record.source_id
                    ).first()

                    checked_time = (
                        record.checked_at.strftime("%d %b %Y, %I:%M %p")
                        if record.checked_at
                        else "Not available"
                    )

                    source_name = (
                        source.name if source else "Unknown source"
                    )

                    with st.expander(
                        f"{source_name} — {record.status}"
                    ):
                        st.write("**Checked at:**", checked_time)
                        st.write("**Status:**", record.status)
                        st.write("**Details:**", record.message or "No details")

    except Exception as error:
        st.error(f"Signal Feed error: {error}")

    finally:
        db.close()


# --------------------------------------------------
# EXECUTIVE REPORTS
# --------------------------------------------------

elif page == "Reports":

    st.header("Monday Morning Intelligence Brief")

    def clean_snippet(raw_text, limit=450):
        text = " ".join((raw_text or "").split())

        if len(text) > limit:
            text = text[:limit].rsplit(" ", 1)[0] + "..."

        return text

    db = SessionLocal()

    try:
        companies = db.query(Company).all()

        if companies:

            company = st.selectbox(
                "Select company",
                companies,
                format_func=lambda c: c.name,
                key="report_company"
            )

            signals = db.query(Signal).filter(
                Signal.company_id == company.id
            ).order_by(Signal.id.desc()).all()

            approved_sources = db.query(Source).filter(
                Source.company_id == company.id,
                Source.is_approved == 1
            ).all()

            interview_answers = db.query(InterviewAnswer).filter(
                InterviewAnswer.company_id == company.id
            ).all()

            monitoring_checks = db.query(MonitoringCheck).filter(
                MonitoringCheck.company_id == company.id
            ).order_by(MonitoringCheck.id.desc()).all()

            if st.button("Generate Intelligence Brief"):

                observations = []
                opportunities = []
                risks = []

                opportunity_keywords = [
                    "growth", "expand", "expansion", "opportunity",
                    "partnership", "launch", "new service", "investment",
                    "innovation", "demand"
                ]

                risk_keywords = [
                    "risk", "decline", "challenge", "crisis",
                    "restriction", "regulation", "loss", "competition",
                    "delay", "problem", "warning"
                ]

                for signal in signals:

                    title = signal.title or "Untitled source"
                    snippet = clean_snippet(signal.evidence_snippet)
                    content = (title + " " + snippet).lower()

                    observations.append(
                        f"{title}: {snippet} | Source: {signal.url}"
                    )

                    if any(
                        keyword in content
                        for keyword in opportunity_keywords
                    ):
                        opportunities.append(
                            f"{title}: {snippet} | Source: {signal.url}"
                        )

                    if any(
                        keyword in content
                        for keyword in risk_keywords
                    ):
                        risks.append(
                            f"{title}: {snippet} | Source: {signal.url}"
                        )

                new_records = sum(
                    1 for check in monitoring_checks
                    if check.status == "New Record"
                )

                unchanged_records = sum(
                    1 for check in monitoring_checks
                    if check.status == "Unchanged"
                )

                failed_records = sum(
                    1 for check in monitoring_checks
                    if check.status == "Failed"
                )

                st.subheader(f"Executive Brief: {company.name}")

                st.write("**Company:**", company.name)
                st.write("**Website:**", company.website)
                st.write("**Industry:**", company.industry or "Not specified")
                st.write("**Evidence records:**", len(signals))
                st.write("**Approved sources:**", len(approved_sources))

                st.divider()

                st.subheader("1. Verified Observations")

                if observations:
                    for observation in observations:
                        st.markdown(f"- {observation}")
                else:
                    st.info("No verified evidence collected yet.")

                st.divider()

                st.subheader("2. Potential Business Opportunities")

                if opportunities:
                    st.caption(
                        "Keyword-based signals from collected evidence. "
                        "These are leads for investigation, not confirmed opportunities."
                    )

                    for item in opportunities:
                        st.markdown(f"- {item}")

                else:
                    st.info(
                        "No clear opportunity keywords were identified "
                        "in the collected evidence."
                    )

                st.divider()

                st.subheader("3. Potential Business Risks")

                if risks:
                    st.caption(
                        "Keyword-based signals requiring further verification."
                    )

                    for item in risks:
                        st.markdown(f"- {item}")

                else:
                    st.info(
                        "No clear risk keywords were identified "
                        "in the collected evidence."
                    )

                st.divider()

                st.subheader("4. Company Intelligence Profile")

                answered = [
                    item for item in interview_answers
                    if not item.is_skipped and item.answer
                ]

                if answered:

                    for item in sorted(
                        answered,
                        key=lambda x: x.question_number
                    ):
                        with st.expander(
                            f"Question {item.question_number}: {item.question}"
                        ):
                            st.write(item.answer)

                else:
                    st.info(
                        "Complete the Company Interview to add internal "
                        "company context to this report."
                    )

                st.divider()

                st.subheader("5. Monitoring Performance")

                col1, col2, col3 = st.columns(3)

                col1.metric("New Records", new_records)
                col2.metric("Unchanged Checks", unchanged_records)
                col3.metric("Failed Checks", failed_records)

                st.caption(
                    "These counts reflect recorded monitoring checks, "
                    "not necessarily unique sources."
                )

                st.divider()

                st.subheader("6. Intelligence Gaps")

                gaps = []

                if len(signals) < 30:
                    gaps.append(
                        f"Only {len(signals)} evidence records collected; "
                        f"{30 - len(signals)} more needed to reach the "
                        "30-record assignment target."
                    )

                if len(approved_sources) < 20:
                    gaps.append(
                        f"Only {len(approved_sources)} approved sources; "
                        "the target is at least 20."
                    )

                if not answered:
                    gaps.append(
                        "Company interview answers are not yet available."
                    )

                if failed_records:
                    gaps.append(
                        f"{failed_records} monitoring checks failed. "
                        "Review failed sources before relying on them."
                    )

                if not gaps:
                    gaps.append(
                        "Review evidence freshness and source coverage "
                        "before making strategic decisions."
                    )

                for gap in gaps:
                    st.markdown(f"- {gap}")

                st.divider()

                st.subheader("7. Recommended Actions")

                actions = [
                    "Review newly collected evidence and verify important changes.",
                    "Investigate potential opportunities and risks against their original sources.",
                    "Review failed monitoring checks and replace inaccessible sources where appropriate.",
                    "Complete missing company interview answers.",
                    "Expand customer, competitor and market intelligence coverage.",
                    "Use verified findings to decide the next week's priorities."
                ]

                for number, action in enumerate(actions, start=1):
                    st.markdown(f"{number}. {action}")

                pdf_sections = [

                    ("Company Information", [
                        f"Company: {company.name}",
                        f"Website: {company.website}",
                        f"Industry: {company.industry or 'Not specified'}",
                        f"Evidence records: {len(signals)}",
                        f"Approved sources: {len(approved_sources)}"
                    ]),

                    ("Verified Observations", observations or [
                        "No verified evidence collected yet."
                    ]),

                    ("Potential Business Opportunities", opportunities or [
                        "No clear opportunity keywords identified."
                    ]),

                    ("Potential Business Risks", risks or [
                        "No clear risk keywords identified."
                    ]),

                    ("Company Intelligence Interview", [
                        f"Q{item.question_number}: {item.question}\n"
                        f"Answer: {item.answer}"
                        for item in answered
                    ] or ["No interview answers available."]),

                    ("Monitoring Performance", [
                        f"New records: {new_records}",
                        f"Unchanged checks: {unchanged_records}",
                        f"Failed checks: {failed_records}"
                    ]),

                    ("Intelligence Gaps", gaps),

                    ("Recommended Actions", actions),

                    ("Methodology", [
                        "Observations are based on collected public-source records.",
                        "Opportunity and risk sections use keyword-based classification "
                        "and are leads for investigation, not confirmed conclusions.",
                        "Source content and company interview responses should be "
                        "independently reviewed before strategic decisions."
                    ])
                ]

                pdf = create_pdf(
                    f"Monday Morning Brief - {company.name}",
                    pdf_sections
                )

                st.download_button(
                    "Download Brief as PDF",
                    data=pdf,
                    file_name=f"{company.name}_Intelligence_Brief.pdf",
                    mime="application/pdf"
                )

        else:
            st.info("Add a company first.")

    except Exception as error:
        st.error(f"Report error: {error}")

    finally:
        db.close()

# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

elif page == "Settings":

    st.header("Settings")

    st.subheader("Monitoring Preferences")

    frequency = st.selectbox(
        "Monitoring frequency",
        ["Daily", "Weekly", "Monthly"]
    )

    timezone_choice = st.selectbox(
        "Timezone",
        ["Asia/Kolkata", "UTC", "Europe/London", "America/New_York"]
    )

    st.write("Selected frequency:", frequency)
    st.write("Selected timezone:", timezone_choice)

    st.caption(
        "These are currently display preferences. "
        "Automated scheduling has not yet been configured."
    )
