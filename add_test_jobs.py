#!/usr/bin/env python3
"""
Add Test Jobs to Database
This bypasses web scraping and adds fake jobs for testing
"""

from database import SessionLocal, Job
from datetime import datetime

print("=" * 60)
print("🧪 ADDING TEST JOBS TO DATABASE")
print("=" * 60)
print()

db = SessionLocal()

# Test jobs with various skills
test_jobs = [
    {
        "company_id": 1,  # Google
        "title": "Junior Software Engineer - Python",
        "description": """
        We're looking for a talented Junior Software Engineer to join our team.
        You'll work with Python, JavaScript, and SQL to build scalable applications.
        Perfect for recent graduates with strong programming fundamentals.
        
        Requirements:
        - Python programming
        - JavaScript knowledge
        - SQL database experience
        - Git version control
        - Problem-solving skills
        """,
        "url": "https://example.com/jobs/python-engineer-001",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "requirements": "Python, JavaScript, SQL, Git",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 2,  # Microsoft
        "title": "Software Development Engineer - New Grad",
        "description": """
        Microsoft is hiring new graduates for our Software Development team.
        Work on cloud technologies using Java, Python, and AWS.
        Excellent opportunity for entry-level engineers.
        
        Requirements:
        - Java or Python
        - Cloud platforms (AWS/Azure)
        - Docker/Kubernetes
        - CS degree or equivalent
        """,
        "url": "https://example.com/jobs/sde-newgrad-002",
        "location": "Seattle, WA",
        "job_type": "Full-time",
        "requirements": "Java, Python, AWS, Docker, Kubernetes",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 3,  # Amazon
        "title": "Frontend Developer Intern",
        "description": """
        Summer internship opportunity for frontend developers.
        Build user interfaces with React, JavaScript, and modern web technologies.
        
        Requirements:
        - React.js experience
        - JavaScript proficiency
        - HTML/CSS skills
        - Portfolio of projects
        """,
        "url": "https://example.com/jobs/frontend-intern-003",
        "location": "Remote",
        "job_type": "Internship",
        "requirements": "React, JavaScript, HTML, CSS",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 4,  # Meta
        "title": "Full Stack Engineer - Entry Level",
        "description": """
        Join our engineering team as a Full Stack Developer.
        Work with Node.js, React, and PostgreSQL to build amazing products.
        
        Requirements:
        - Node.js backend development
        - React frontend experience
        - SQL databases
        - RESTful API design
        """,
        "url": "https://example.com/jobs/fullstack-entry-004",
        "location": "Menlo Park, CA",
        "job_type": "Full-time",
        "requirements": "Node.js, React, SQL, REST APIs",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 5,  # Apple
        "title": "iOS Developer - New Grad Program",
        "description": """
        Apple's New Grad Program for iOS developers.
        Build apps for iPhone and iPad using Swift.
        
        Requirements:
        - Swift programming
        - iOS development
        - Understanding of Apple platforms
        - Computer Science fundamentals
        """,
        "url": "https://example.com/jobs/ios-newgrad-005",
        "location": "Cupertino, CA",
        "job_type": "Full-time",
        "requirements": "Swift, iOS, Xcode",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 6,  # Netflix
        "title": "Data Engineer Intern",
        "description": """
        Work with big data at Netflix. Process and analyze data using Python.
        
        Requirements:
        - Python programming
        - SQL expertise
        - Data processing experience
        - Statistics knowledge
        """,
        "url": "https://example.com/jobs/data-intern-006",
        "location": "Los Gatos, CA",
        "job_type": "Internship",
        "requirements": "Python, SQL, Data Analysis",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 7,  # Uber
        "title": "Backend Engineer - Junior",
        "description": """
        Build scalable backend systems with Go and Python.
        Work on microservices architecture.
        
        Requirements:
        - Python or Go
        - Microservices
        - Docker
        - Distributed systems
        """,
        "url": "https://example.com/jobs/backend-junior-007",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "requirements": "Python, Go, Docker, Microservices",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 8,  # Lyft
        "title": "Machine Learning Engineer - New Grad",
        "description": """
        Apply machine learning to real-world problems.
        Work with Python, TensorFlow, and large datasets.
        
        Requirements:
        - Python programming
        - Machine Learning fundamentals
        - TensorFlow or PyTorch
        - Statistics and math
        """,
        "url": "https://example.com/jobs/ml-newgrad-008",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "requirements": "Python, Machine Learning, TensorFlow",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 9,  # Twitter
        "title": "DevOps Engineer Intern",
        "description": """
        Learn DevOps practices at Twitter.
        Work with AWS, Docker, Kubernetes, and CI/CD.
        
        Requirements:
        - Linux/Unix knowledge
        - Docker experience
        - AWS or cloud platforms
        - Scripting (Python/Bash)
        """,
        "url": "https://example.com/jobs/devops-intern-009",
        "location": "Remote",
        "job_type": "Internship",
        "requirements": "AWS, Docker, Kubernetes, Linux",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 10,  # Salesforce
        "title": "Junior Java Developer",
        "description": """
        Join our Java development team.
        Build enterprise applications for our customers.
        
        Requirements:
        - Java programming
        - Spring Framework
        - SQL databases
        - RESTful services
        """,
        "url": "https://example.com/jobs/java-junior-010",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "requirements": "Java, Spring, SQL, REST APIs",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    }
]

print(f"📝 Adding {len(test_jobs)} test jobs...\n")

added_count = 0
for i, job_data in enumerate(test_jobs, 1):
    # Check if job already exists
    existing = db.query(Job).filter(Job.url == job_data["url"]).first()
    
    if not existing:
        job = Job(**job_data)
        db.add(job)
        added_count += 1
        print(f"  ✅ {i}. {job_data['title']} ({job_data['location']})")
    else:
        print(f"  ⏭️  {i}. {job_data['title']} (already exists)")

db.commit()

print()
print("=" * 60)
print(f"✅ SUCCESS! Added {added_count} new test jobs!")
print("=" * 60)
print()

# Show stats
from database import Student, Company, JobMatch

total_students = db.query(Student).count()
total_companies = db.query(Company).count()
total_jobs = db.query(Job).count()
total_matches = db.query(JobMatch).count()

print("📊 Database Stats:")
print(f"   Students: {total_students}")
print(f"   Companies: {total_companies}")
print(f"   Jobs: {total_jobs}")
print(f"   Matches: {total_matches}")
print()

db.close()

print("🎯 Next Steps:")
print()
print("1. Run matching:")
print("   python3 run_pipeline.py --match-only")
print()
print("2. Check matches:")
print("   http://localhost:8000/students/1/matches")
print()
print("3. Or use curl:")
print("   curl http://localhost:8000/students/1/matches")
print()
print("=" * 60)

