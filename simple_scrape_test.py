#!/usr/bin/env python3
"""
Simple LinkedIn Scraper - NO Playwright needed!
Works right now with just requests
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company
from datetime import datetime

print("=" * 60)
print("🌐 SIMPLE LINKEDIN SCRAPER TEST")
print("=" * 60)
print()
print("✅ No Playwright needed - works right now!")
print()

url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=software%20engineer&location=United%20States&f_E=2&start=0"

print("🔍 Scraping LinkedIn Jobs API...")
print()

try:
    response = requests.get(url, headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }, timeout=10)
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        job_cards = soup.find_all('li')
        
        jobs = []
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
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': location,
                        'url': link
                    })
                    
            except:
                continue
        
        print(f"✅ Found {len(jobs)} jobs!")
        print()
        
        if jobs:
            print("📋 Sample Jobs:")
            print("-" * 60)
            for i, job in enumerate(jobs[:10], 1):
                print(f"\n{i}. {job['title']}")
                print(f"   🏢 {job['company']}")
                print(f"   📍 {job['location']}")
                print(f"   🔗 {job['url'][:70]}...")
            
            print()
            print("-" * 60)
            print()
            
            save = input("💾 Save these jobs to database? (y/n): ").lower()
            
            if save == 'y':
                db = SessionLocal()
                
                # Get or create company
                company = db.query(Company).filter(Company.name == "LinkedIn Jobs").first()
                if not company:
                    company = Company(
                        name="LinkedIn Jobs",
                        career_page_url="https://www.linkedin.com/jobs",
                        scraper_type="simple",
                        is_active=True
                    )
                    db.add(company)
                    db.commit()
                    db.refresh(company)
                
                saved = 0
                for job_data in jobs:
                    existing = db.query(Job).filter(Job.url == job_data['url']).first()
                    if not existing and job_data['url']:
                        job = Job(
                            company_id=company.id,
                            title=job_data['title'],
                            description=f"Position at {job_data['company']}. View on LinkedIn for details.",
                            url=job_data['url'],
                            location=job_data['location'],
                            job_type="Full-time",
                            accepts_fresh_graduates=True,
                            is_active=True,
                            scraped_at=datetime.utcnow()
                        )
                        db.add(job)
                        saved += 1
                
                db.commit()
                db.close()
                
                print(f"\n✅ Saved {saved} jobs to database!")
                print()
                print("🎯 Next steps:")
                print("   1. Run matching: python3 run_pipeline.py --match-only")
                print("   2. Check results: http://localhost:8000/students/1/matches")
        else:
            print("❌ No jobs found. LinkedIn might be blocking.")
            
    else:
        print(f"❌ Failed: HTTP {response.status_code}")
        print("LinkedIn might be blocking requests.")

except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print()
print("💡 For better results, install Playwright:")
print("   pip3 install playwright")
print("   playwright install firefox")
print("   python3 test_real_scraping.py")
print()

