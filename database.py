
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Database location
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite:///{DATA_DIR / 'signalstack.db'}"

# Database connection
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Company table
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    website = Column(String(500), unique=True, nullable=False)
    industry = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)


# Research pages table
class ResearchPage(Base):
    __tablename__ = "research_pages"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    title = Column(String(500), nullable=True)
    url = Column(String(1000), nullable=False)
    content = Column(Text, nullable=True)
    researched_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


# Interview answers table
class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    question_number = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    is_skipped = Column(Integer, default=0)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )


# Intelligence sources table
class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=False
    )

    name = Column(String(300), nullable=False)
    url = Column(String(1000), nullable=False)
    category = Column(String(50), nullable=False)

    reason = Column(Text, nullable=False)

    # 1 = approved, 0 = pending
    is_approved = Column(Integer, default=0)

    # Active, Inactive, Failed or Pending
    status = Column(String(50), default="Pending")

    last_checked = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)

    title = Column(String(500), nullable=True)
    url = Column(String(1000), nullable=False)
    category = Column(String(50), nullable=False)
    evidence_snippet = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False)

    collected_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

# Monitoring history table
class MonitoringCheck(Base):
    __tablename__ = "monitoring_checks"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=False
    )

    source_id = Column(
        Integer,
        ForeignKey("sources.id"),
        nullable=False
    )

    status = Column(String(50), nullable=False)

    message = Column(Text, nullable=True)

    checked_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

# Create database tables
def create_database():
    Base.metadata.create_all(bind=engine)
