#!/usr/bin/env python3
"""
Test Real-Time Scraping with Advanced Scraper
This actually works with LinkedIn, Indeed, and other sites!
"""

import asyncio
from scrapers.advanced_scraper import scrape_jobs_sync, PlaywrightScraper
from database import SessionLocal, Job, Company
from datetime import datetime

print("=" * 60)
print("🌐 TESTING REAL-TIME JOB SCRAPING")
print("=" * 60)
print()

print("📝 This will scrape REAL jobs from:")
print("   ✅ LinkedIn")
print("   ✅ Indeed")
print("   ✅ Google Careers")
print()

# Customize your search
KEYWORDS = "software engineer entry level"
LOCATION = "United States"

print(f"🔍 Searching for: {KEYWORDS}")
print(f"📍 Location: {LOCATION}")
print()
print("⏳ Starting scrape (this may take 1-2 minutes)...")
print("-" * 60)
print()

try:
    # Run the scraper
    jobs = scrape_jobs_sync(KEYWORDS, LOCATION)
    
    print()
    print("=" * 60)
    print(f"✅ SUCCESS! Found {len(jobs)} REAL jobs!")
    print("=" * 60)
    print()
    
    if jobs:
        print("📋 Sample Jobs Found:")
        print("-" * 60)
        
        for i, job in enumerate(jobs[:10], 1):
            print(f"\n{i}. {job.title}")
            print(f"   📍 {job.location}")
            print(f"   🔗 {job.url}")
        
        print()
        print("-" * 60)
        print()
        
        # Ask if user wants to save to database
        response = input("💾 Save these jobs to database? (y/n): ").lower()
        
        if response == 'y':
            db = SessionLocal()
            
            # Get or create a company for aggregated jobs
            company = db.query(Company).filter(Company.name == "Job Boards").first()
            if not company:
                company = Company(
                    name="Job Boards",
                    career_page_url="https://linkedin.com,https://indeed.com",
                    scraper_type="advanced",
                    is_active=True
                )
                db.add(company)
                db.commit()
                db.refresh(company)
            
            saved_count = 0
            for job_data in jobs:
                # Check if exists
                existing = db.query(Job).filter(Job.url == job_data.url).first()
                
                if not existing and job_data.url:  # Only save if has URL
                    job = Job(
                        company_id=company.id,
                        title=job_data.title,
                        description=job_data.description,
                        url=job_data.url,
                        location=job_data.location,
                        job_type=job_data.job_type or "Full-time",
                        accepts_fresh_graduates=True,
                        is_active=True,
                        scraped_at=datetime.utcnow(),
                        raw_data=job_data.raw_data
                    )
                    db.add(job)
                    saved_count += 1
            
            db.commit()
            db.close()
            
            print(f"\n✅ Saved {saved_count} new jobs to database!")
            print()
            print("🎯 Next steps:")
            print("   1. Run matching: python3 run_pipeline.py --match-only")
            print("   2. Check matches: http://localhost:8000/students/1/matches")
    
    else:
        print("❌ No jobs found. This might mean:")
        print("   - Sites are blocking (try with headless=False to see browser)")
        print("   - Network issues")
        print("   - Search terms too specific")
        print()
        print("💡 Try running with different keywords")

except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    print()
    print("🔧 Make sure you installed Playwright:")
    print("   pip install playwright")
    print("   playwright install firefox")
    print()

print()
print("=" * 60)

