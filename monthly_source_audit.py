
from datetime import datetime, timedelta, timezone
from pathlib import Path
from collections import Counter
import csv

from database import (
    SessionLocal,
    Company,
    Source,
    MonitoringCheck,
    create_database
)


def run_monthly_audit():
    create_database()

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=30)

    db = SessionLocal()

    try:
        filename = (
            reports_dir /
            f"source_health_audit_{now.strftime('%Y_%m')}.csv"
        )

        rows = []

        companies = db.query(Company).all()

        for company in companies:
            sources = (
                db.query(Source)
                .filter(
                    Source.company_id == company.id,
                    Source.is_approved == 1
                )
                .all()
            )

            print(f"\nCompany: {company.name}")
            print(f"Approved sources: {len(sources)}")

            for source in sources:
                checks = (
                    db.query(MonitoringCheck)
                    .filter(
                        MonitoringCheck.source_id == source.id,
                        MonitoringCheck.checked_at >= cutoff
                    )
                    .all()
                )

                counts = Counter(check.status for check in checks)

                latest_check = (
                    db.query(MonitoringCheck)
                    .filter(MonitoringCheck.source_id == source.id)
                    .order_by(MonitoringCheck.checked_at.desc())
                    .first()
                )

                last_checked = (
                    latest_check.checked_at.isoformat()
                    if latest_check and latest_check.checked_at
                    else "Never"
                )

                checked_at = latest_check.checked_at if latest_check else None

                if checked_at is not None:
                    if checked_at.tzinfo is not None:
                        checked_at = checked_at.astimezone(timezone.utc).replace(tzinfo=None)
                    else:
                        checked_at = checked_at.replace(tzinfo=None)

                if not latest_check:
                    health = "Never Checked"
                elif checked_at < cutoff.replace(tzinfo=None):
                    health = "Stale"
                elif latest_check.status == "Failed":
                    health = "Failed"
                else:
                    health = "Recently Checked"

                rows.append({
                    "Company": company.name,
                    "Source": source.name,
                    "URL": source.url,
                    "Category": source.category,
                    "Health": health,
                    "Checks in Last 30 Days": len(checks),
                    "New Records": counts.get("New Record", 0),
                    "Unchanged": counts.get("Unchanged", 0),
                    "Failed Checks": counts.get("Failed", 0),
                    "Last Checked": last_checked
                })

                print(f"  - {source.name}: {health}")

        fieldnames = [
            "Company",
            "Source",
            "URL",
            "Category",
            "Health",
            "Checks in Last 30 Days",
            "New Records",
            "Unchanged",
            "Failed Checks",
            "Last Checked"
        ]

        with filename.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        print("\nMonthly source-health audit completed.")
        print(f"Sources audited: {len(rows)}")
        print(f"Report saved: {filename}")

    finally:
        db.close()


if __name__ == "__main__":
    run_monthly_audit()
