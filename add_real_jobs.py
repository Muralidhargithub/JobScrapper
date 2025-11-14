#!/usr/bin/env python3
"""
Add REAL Jobs with actual URLs
Manually collected from company career pages
"""

from database import SessionLocal, Job
from datetime import datetime

print("=" * 60)
print("🌐 ADDING REAL JOBS WITH ACTUAL URLs")
print("=" * 60)
print()

db = SessionLocal()

# REAL JOBS - Replace these with actual job postings you find!
# Go to company websites and copy real job URLs
real_jobs = [
    {
        "company_id": 1,  # Google
        "title": "Software Engineer, Early Career",
        "description": """
        Google is looking for early career software engineers.
        Work on products used by billions worldwide.
        """,
        "url": "https://www.google.com/about/careers/applications/jobs/results/",  # ← ADD REAL URL HERE
        "location": "Mountain View, CA",
        "job_type": "Full-time",
        "requirements": "Python, Java, C++, Data Structures",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    {
        "company_id": 2,  # Microsoft
        "title": "Software Engineer - New Grad",
        "description": """
        Join Microsoft as a new graduate software engineer.
        """,
        "url": "https://careers.microsoft.com/us/en/",  # ← ADD REAL URL HERE
        "location": "Redmond, WA",
        "job_type": "Full-time",
        "requirements": "C#, .NET, Azure",
        "accepts_fresh_graduates": True,
        "is_active": True,
        "scraped_at": datetime.utcnow()
    },
    # ADD MORE REAL JOBS HERE!
    # Go to:
    # - LinkedIn Jobs
    # - Indeed
    # - Company career pages
    # - Copy REAL job URLs
]

print("📝 INSTRUCTIONS:")
print()
print("1. Visit company career pages:")
print("   - Google Careers: https://careers.google.com/")
print("   - Microsoft Careers: https://careers.microsoft.com/")
print("   - Apple Jobs: https://jobs.apple.com/")
print("   - LinkedIn: https://www.linkedin.com/jobs/")
print()
print("2. Find jobs that match your skills")
print()
print("3. Copy the REAL job URL")
print()
print("4. Edit this file (add_real_jobs.py) and paste URLs")
print()
print("5. Run: python3 add_real_jobs.py")
print()
print("=" * 60)
print()

# Uncomment below when you've added real URLs
"""
print(f"📝 Adding {len(real_jobs)} real jobs...\n")

added_count = 0
for i, job_data in enumerate(real_jobs, 1):
    existing = db.query(Job).filter(Job.url == job_data["url"]).first()
    
    if not existing:
        job = Job(**job_data)
        db.add(job)
        added_count += 1
        print(f"  ✅ {i}. {job_data['title']}")
    else:
        print(f"  ⏭️  {i}. {job_data['title']} (already exists)")

db.commit()
print(f"\n✅ Added {added_count} real jobs!")
"""

db.close()

