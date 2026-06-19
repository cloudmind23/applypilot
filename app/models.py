from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, Float, Boolean
)
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

engine = create_engine(
    settings.database_url, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, index=True)          # greenhouse / lever / usajobs / adzuna
    source_id = Column(String, unique=True, index=True)  # dedup key
    title = Column(String)
    company = Column(String)
    location = Column(String)
    url = Column(String)
    description_raw = Column(Text)
    posted_at = Column(DateTime, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    fit_score = Column(Float, nullable=True)
    fit_reasoning = Column(Text, nullable=True)
    scored = Column(Boolean, default=False)

    tailored_resume_bullets = Column(Text, nullable=True)
    cover_letter = Column(Text, nullable=True)
    drafted = Column(Boolean, default=False)

    status = Column(String, default="new")  # new -> reviewed -> applied -> rejected -> skipped
    applied_at = Column(DateTime, nullable=True)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
