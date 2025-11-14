from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import settings

Base = declarative_base()


class Company(Base):
    """Companies to scrape"""
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    career_page_url = Column(String(500), nullable=False, unique=True)
    scraper_type = Column(String(50), default="general")  # general, greenhouse, lever, workday
    is_active = Column(Boolean, default=True)
    last_scraped = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    jobs = relationship("Job", back_populates="company")


class Job(Base):
    """Scraped job postings"""
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    url = Column(String(500), nullable=False, unique=True)
    location = Column(String(255), nullable=True)
    job_type = Column(String(100), nullable=True)  # Full-time, Internship, etc.
    salary_range = Column(String(100), nullable=True)
    requirements = Column(Text, nullable=True)
    
    # For student filtering
    accepts_fresh_graduates = Column(Boolean, default=False)
    min_gpa = Column(Float, nullable=True)
    
    # Metadata
    scraped_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    raw_data = Column(JSON, nullable=True)
    
    company = relationship("Company", back_populates="jobs")
    matches = relationship("JobMatch", back_populates="job")


class Student(Base):
    """Student profiles"""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(50), nullable=True)  # For WhatsApp
    
    # Profile Information
    name = Column(String(255), nullable=False)
    university = Column(String(255), nullable=True)
    graduation_year = Column(Integer, nullable=True)
    gpa = Column(Float, nullable=True)
    major = Column(String(255), nullable=True)
    
    # Skills and Preferences
    skills = Column(JSON, nullable=True)  # List of skills
    preferred_locations = Column(JSON, nullable=True)  # List of locations
    preferred_job_types = Column(JSON, nullable=True)  # Full-time, Internship, etc.
    minimum_salary = Column(Integer, nullable=True)
    
    # Additional info for AI matching
    resume_text = Column(Text, nullable=True)
    projects = Column(JSON, nullable=True)
    experience = Column(Text, nullable=True)
    
    # Settings
    notification_email = Column(Boolean, default=True)
    notification_whatsapp = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    matches = relationship("JobMatch", back_populates="student")


class JobMatch(Base):
    """AI-generated job matches for students"""
    __tablename__ = "job_matches"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    
    # Matching scores
    overall_score = Column(Float, nullable=False)  # 0-1
    skills_match_score = Column(Float, nullable=True)
    location_match_score = Column(Float, nullable=True)
    experience_match_score = Column(Float, nullable=True)
    
    # AI-generated explanation
    match_reasoning = Column(Text, nullable=True)
    
    # Status
    notified = Column(Boolean, default=False)
    notified_at = Column(DateTime, nullable=True)
    viewed = Column(Boolean, default=False)
    applied = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="matches")
    job = relationship("Job", back_populates="matches")


# Database setup
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

