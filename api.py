from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
import os

from database import (
    init_db, get_db, Student, Company, Job, JobMatch,
    SessionLocal
)
from scrapers.scraper_manager import ScraperManager
from ai_matcher import AIJobMatcher
from notifications import NotificationService
from scheduler import scheduler

# Initialize FastAPI app
app = FastAPI(
    title="Hidden Job Board Scraper API",
    description="API for job scraping, AI matching, and student notifications",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory (for registration form)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize services
scraper_manager = ScraperManager()
ai_matcher = AIJobMatcher()
notification_service = NotificationService()


# Pydantic models for API
class StudentCreate(BaseModel):
    email: EmailStr
    name: str
    phone: Optional[str] = None
    university: Optional[str] = None
    graduation_year: Optional[int] = None
    gpa: Optional[float] = None
    major: Optional[str] = None
    skills: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_job_types: Optional[List[str]] = None
    minimum_salary: Optional[int] = None
    resume_text: Optional[str] = None
    experience: Optional[str] = None
    notification_email: bool = True
    notification_whatsapp: bool = False


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    university: Optional[str] = None
    graduation_year: Optional[int] = None
    gpa: Optional[float] = None
    major: Optional[str] = None
    skills: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_job_types: Optional[List[str]] = None
    minimum_salary: Optional[int] = None
    resume_text: Optional[str] = None
    experience: Optional[str] = None
    notification_email: Optional[bool] = None
    notification_whatsapp: Optional[bool] = None
    is_active: Optional[bool] = None


class CompanyCreate(BaseModel):
    name: str
    career_page_url: str
    scraper_type: str = "general"


class StudentResponse(BaseModel):
    id: int
    email: str
    name: str
    university: Optional[str]
    major: Optional[str]
    gpa: Optional[float]
    skills: Optional[List[str]]
    preferred_locations: Optional[List[str]]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: int
    title: str
    url: str
    location: Optional[str]
    job_type: Optional[str]
    company_name: str
    scraped_at: datetime
    
    class Config:
        from_attributes = True


class JobMatchResponse(BaseModel):
    id: int
    job: JobResponse
    overall_score: float
    match_reasoning: Optional[str]
    notified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database and start scheduler"""
    init_db()
    scheduler.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Stop scheduler on shutdown"""
    scheduler.stop()


# Health check
@app.get("/")
async def root():
    return {
        "message": "Hidden Job Board Scraper API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "api_docs": "/docs",
            "register": "/register",
            "students": "/students/",
            "jobs": "/jobs/",
            "stats": "/stats"
        }
    }


@app.get("/register")
async def register_page():
    """Serve the student registration form"""
    if os.path.exists("static/register.html"):
        return FileResponse("static/register.html")
    else:
        return {
            "message": "Registration form not found",
            "help": "Create the static/register.html file to enable the web form"
        }


# Student endpoints
@app.post("/students/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(student_data: StudentCreate, db: Session = Depends(get_db)):
    """Register a new student"""
    # Check if student already exists
    existing = db.query(Student).filter(Student.email == student_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student with this email already exists"
        )
    
    student = Student(**student_data.dict())
    db.add(student)
    db.commit()
    db.refresh(student)
    
    return student


@app.get("/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: int, db: Session = Depends(get_db)):
    """Get student by ID"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    return student


@app.get("/students/email/{email}", response_model=StudentResponse)
async def get_student_by_email(email: str, db: Session = Depends(get_db)):
    """Get student by email"""
    student = db.query(Student).filter(Student.email == email).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    return student


@app.put("/students/{student_id}", response_model=StudentResponse)
async def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    """Update student profile"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Update fields
    for field, value in student_data.dict(exclude_unset=True).items():
        setattr(student, field, value)
    
    student.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(student)
    
    return student


@app.get("/students/{student_id}/matches")
async def get_student_matches(
    student_id: int,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get job matches for a student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    matches = db.query(JobMatch).filter(
        JobMatch.student_id == student_id
    ).order_by(
        JobMatch.overall_score.desc()
    ).limit(limit).all()
    
    # Format response
    result = []
    for match in matches:
        job = match.job
        result.append({
            "id": match.id,
            "overall_score": match.overall_score,
            "match_reasoning": match.match_reasoning,
            "notified": match.notified,
            "created_at": match.created_at,
            "job": {
                "id": job.id,
                "title": job.title,
                "url": job.url,
                "location": job.location,
                "job_type": job.job_type,
                "company_name": job.company.name,
                "description": job.description[:200] + "..." if len(job.description) > 200 else job.description
            }
        })
    
    return result


# Company endpoints
@app.post("/companies/", status_code=status.HTTP_201_CREATED)
async def add_company(company_data: CompanyCreate):
    """Add a new company to scrape"""
    company = scraper_manager.add_company(
        name=company_data.name,
        career_page_url=company_data.career_page_url,
        scraper_type=company_data.scraper_type
    )
    
    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to add company"
        )
    
    return {
        "id": company.id,
        "name": company.name,
        "career_page_url": company.career_page_url,
        "message": "Company added successfully"
    }


@app.get("/companies/")
async def list_companies(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all companies"""
    companies = db.query(Company).offset(skip).limit(limit).all()
    return companies


@app.get("/jobs/")
async def list_jobs(
    skip: int = 0,
    limit: int = 50,
    company_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List jobs with optional company filter"""
    query = db.query(Job).filter(Job.is_active == True)
    
    if company_id:
        query = query.filter(Job.company_id == company_id)
    
    jobs = query.order_by(Job.scraped_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for job in jobs:
        result.append({
            "id": job.id,
            "title": job.title,
            "url": job.url,
            "location": job.location,
            "job_type": job.job_type,
            "company_name": job.company.name,
            "scraped_at": job.scraped_at
        })
    
    return result


# Admin/Trigger endpoints
@app.post("/admin/scrape-now")
async def trigger_scraping():
    """Manually trigger job scraping"""
    try:
        summary = scraper_manager.scrape_all_companies()
        return {
            "status": "success",
            "message": "Scraping completed",
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scraping failed: {str(e)}"
        )


@app.post("/admin/match-now")
async def trigger_matching():
    """Manually trigger AI matching"""
    try:
        summary = ai_matcher.match_all_students()
        return {
            "status": "success",
            "message": "Matching completed",
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Matching failed: {str(e)}"
        )


@app.post("/admin/notify-now")
async def trigger_notifications():
    """Manually trigger notifications"""
    try:
        summary = notification_service.send_daily_notifications()
        return {
            "status": "success",
            "message": "Notifications sent",
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Notifications failed: {str(e)}"
        )


@app.post("/admin/run-pipeline")
async def trigger_full_pipeline():
    """Run complete pipeline: scrape, match, notify"""
    try:
        scheduler.run_now()
        return {
            "status": "success",
            "message": "Full pipeline executed"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline failed: {str(e)}"
        )


@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get system statistics"""
    total_students = db.query(Student).filter(Student.is_active == True).count()
    total_companies = db.query(Company).filter(Company.is_active == True).count()
    total_jobs = db.query(Job).filter(Job.is_active == True).count()
    total_matches = db.query(JobMatch).count()
    
    return {
        "total_students": total_students,
        "total_companies": total_companies,
        "total_active_jobs": total_jobs,
        "total_matches": total_matches
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

