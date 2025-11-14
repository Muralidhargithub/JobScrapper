#!/usr/bin/env python3
"""
Scrape jobs for MULTIPLE roles at once
Automatically searches for different job types
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company
from datetime import datetime
import time

print("=" * 60)
print("🌐 MULTI-ROLE JOB SCRAPER")
print("=" * 60)
print()

# Define job roles to search
JOB_ROLES = [
    "software engineer entry level",
    "data analyst entry level",
    "data scientist entry level",
    "web developer entry level",
    "backend developer entry level",
    "frontend developer entry level",
    "full stack developer entry level",
    "iOS developer entry level",
    "Android developer entry level",
    "DevOps engineer entry level",
    "machine learning engineer entry level",
    "business analyst entry level",
]

LOCATION = "United States"

print("📝 Will scrape jobs for these roles:")
for i, role in enumerate(JOB_ROLES, 1):
    print(f"   {i}. {role}")
print()

# Ask user which roles to scrape
print("Options:")
print("  1. Scrape all roles (takes 15-20 minutes)")
print("  2. Choose specific roles")
print("  3. Just scrape first 3 roles (quick test)")
print()

choice = input("Your choice (1/2/3): ").strip()

if choice == "2":
    print("\nEnter role numbers separated by commas (e.g., 1,2,5):")
    selected = input("Roles: ").strip()
    indices = [int(x.strip()) - 1 for x in selected.split(",")]
    roles_to_scrape = [JOB_ROLES[i] for i in indices if 0 <= i < len(JOB_ROLES)]
elif choice == "3":
    roles_to_scrape = JOB_ROLES[:3]
else:
    roles_to_scrape = JOB_ROLES

print()
print(f"🔍 Scraping {len(roles_to_scrape)} job roles...")
print("=" * 60)
print()

all_jobs = []

for role_index, keywords in enumerate(roles_to_scrape, 1):
    print(f"\n[{role_index}/{len(roles_to_scrape)}] Searching: {keywords}")
    print("-" * 60)
    
    # LinkedIn API endpoint
    url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={keywords.replace(' ', '%20')}&location={LOCATION.replace(' ', '%20')}&f_E=2&start=0"
    
    try:
        response = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            job_cards = soup.find_all('li')
            
            found = 0
            for card in job_cards:
                try:
                    title_elem = card.find('h3', class_='base-search-card__title')
                    company_elem = card.find('h4', class_='base-search-card__subtitle')
                    location_elem = card.find('span', class_='job-search-card__location')
                    link_elem = card.find('a', class_='base-card__full-link')
                    
                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
                        location = location_elem.get_text(strip=True) if location_elem else "Not specified"
                        link = link_elem.get('href', '').split('?')[0]
                        
                        all_jobs.append({
                            'title': title,
                            'company': company,
                            'location': location,
                            'url': link,
                            'role_type': keywords
                        })
                        found += 1
                        
                except:
                    continue
            
            print(f"   ✅ Found {found} jobs for {keywords}")
            
        else:
            print(f"   ❌ Failed: HTTP {response.status_code}")
        
        # Be polite - wait between requests
        time.sleep(2)
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

print()
print("=" * 60)
print(f"✅ Total jobs found: {len(all_jobs)}")
print("=" * 60)
print()

if all_jobs:
    print("📋 Sample jobs:")
    print("-" * 60)
    
    # Show sample from different roles
    roles_shown = set()
    shown = 0
    for job in all_jobs:
        if job['role_type'] not in roles_shown and shown < 10:
            print(f"\n{shown + 1}. {job['title']}")
            print(f"   🏢 {job['company']}")
            print(f"   📍 {job['location']}")
            print(f"   🎯 Type: {job['role_type']}")
            print(f"   🔗 {job['url'][:70]}...")
            roles_shown.add(job['role_type'])
            shown += 1
    
    print()
    print("-" * 60)
    print()
    
    save = input("💾 Save all jobs to database? (y/n): ").lower()
    
    if save == 'y':
        db = SessionLocal()
        
        # Get or create company
        company = db.query(Company).filter(Company.name == "LinkedIn Jobs").first()
        if not company:
            company = Company(
                name="LinkedIn Jobs",
                career_page_url="https://www.linkedin.com/jobs",
                scraper_type="multi-role",
                is_active=True
            )
            db.add(company)
            db.commit()
            db.refresh(company)
        
        saved = 0
        for job_data in all_jobs:
            existing = db.query(Job).filter(Job.url == job_data['url']).first()
            if not existing and job_data['url']:
                job = Job(
                    company_id=company.id,
                    title=job_data['title'],
                    description=f"{job_data['role_type']} position at {job_data['company']}. View on LinkedIn for details.",
                    url=job_data['url'],
                    location=job_data['location'],
                    job_type="Full-time",
                    accepts_fresh_graduates=True,
                    is_active=True,
                    scraped_at=datetime.utcnow(),
                    raw_data={'role_type': job_data['role_type']}
                )
                db.add(job)
                saved += 1
        
        db.commit()
        db.close()
        
        print(f"\n✅ Saved {saved} new jobs to database!")
        print()
        print("🎯 Next steps:")
        print("   1. Run matching: python3 run_pipeline.py --match-only")
        print("   2. Check results: http://localhost:8000/students/1/matches")
        print()
        
        # Show breakdown by role
        print("📊 Jobs by role:")
        role_counts = {}
        for job in all_jobs:
            role = job['role_type']
            role_counts[role] = role_counts.get(role, 0) + 1
        
        for role, count in sorted(role_counts.items(), key=lambda x: -x[1]):
            print(f"   {role}: {count} jobs")
    
else:
    print("❌ No jobs found")
    print()
    print("💡 Try:")
    print("   - Check your internet connection")
    print("   - Try different keywords")
    print("   - LinkedIn might be rate-limiting")

print()
print("=" * 60)

