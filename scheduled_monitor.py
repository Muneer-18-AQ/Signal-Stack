import hashlib
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

from database import (
    SessionLocal,
    Company,
    Source,
    Signal,
    MonitoringCheck,
    create_database
)
from modules.source_monitor import check_source


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "scheduled_monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run_monitoring():

    create_database()
    db = SessionLocal()

    try:
        companies = db.query(Company).all()

        for company in companies:

            logging.info("Monitoring company: %s", company.name)

            sources = db.query(Source).filter(
                Source.company_id == company.id,
                Source.is_approved == 1
            ).all()

            for source in sources:

                try:
                    result = check_source(source.url)

                    status = "Failed"
                    message = result.get("error", "Check failed")

                    if result["success"]:

                        content_hash = hashlib.sha256(
                            result["content"].encode("utf-8")
                        ).hexdigest()

                        existing = db.query(Signal).filter(
                            Signal.source_id == source.id,
                            Signal.content_hash == content_hash
                        ).first()

                        if existing:
                            status = "Unchanged"
                            message = "Content unchanged"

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
                            status = "New Record"
                            message = "New content collected"

                        source.status = "Active"

                    else:
                        source.status = "Check Failed"

                    source.last_checked = datetime.now(timezone.utc)

                    db.add(MonitoringCheck(
                        company_id=company.id,
                        source_id=source.id,
                        status=status,
                        message=message,
                        checked_at=datetime.now(timezone.utc)
                    ))

                    db.commit()

                    logging.info(
                        "%s | %s | %s",
                        company.name,
                        source.name,
                        status
                    )

                except Exception:
                    db.rollback()
                    logging.exception(
                        "Failed checking source: %s",
                        source.name
                    )

                time.sleep(1)

    finally:
        db.close()


if __name__ == "__main__":
    logging.info("Scheduled monitoring started.")
    run_monitoring()
    logging.info("Scheduled monitoring completed.")