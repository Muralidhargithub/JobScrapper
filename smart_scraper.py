#!/usr/bin/env python3
"""
SMART JOB SCRAPER - Automatically adapts to your students!

This scraper:
1. Reads all registered students
2. Analyzes their skills
3. Automatically determines what job types to search
4. Scrapes relevant jobs for everyone
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company, Student
from datetime import datetime
import time
from collections import Counter

print("=" * 70)
print("🤖 SMART JOB SCRAPER - AI-Powered Role Detection")
print("=" * 70)
print()

# Initialize database
db = SessionLocal()

# Step 1: Get all students
students = db.query(Student).filter(Student.is_active == True).all()

if not students:
    print("❌ No students found! Register students first.")
    print()
    print("Visit: http://localhost:8000/register")
    db.close()
    exit()

print(f"📊 Found {len(students)} registered students")
print()

# Step 2: Analyze student skills to determine job types
print("🔍 Analyzing student skills...")
print("-" * 70)

all_skills = []
for student in students:
    if student.skills:
        all_skills.extend([skill.lower() for skill in student.skills])

skill_counts = Counter(all_skills)

print(f"\n📈 Top skills across all students:")
for skill, count in skill_counts.most_common(15):
    print(f"   {skill}: {count} students")

print()

# Step 3: Map skills to job search terms
SKILL_TO_JOB_MAPPING = {
    # Programming Languages
    'python': ['python developer', 'backend engineer', 'data scientist', 'machine learning engineer'],
    'java': ['java developer', 'backend engineer', 'software engineer'],
    'javascript': ['javascript developer', 'frontend developer', 'full stack developer', 'web developer'],
    'react': ['react developer', 'frontend developer', 'full stack developer'],
    'node.js': ['node.js developer', 'backend engineer', 'full stack developer'],
    'angular': ['angular developer', 'frontend developer'],
    'vue': ['vue developer', 'frontend developer'],
    
    # Mobile
    'swift': ['ios developer', 'mobile developer'],
    'ios': ['ios developer', 'mobile developer'],
    'kotlin': ['android developer', 'mobile developer'],
    'android': ['android developer', 'mobile developer'],
    'react native': ['mobile developer', 'react native developer'],
    'flutter': ['flutter developer', 'mobile developer'],
    
    # Data & AI
    'sql': ['data analyst', 'data engineer', 'backend engineer'],
    'data analysis': ['data analyst', 'business analyst'],
    'machine learning': ['machine learning engineer', 'data scientist', 'ai engineer'],
    'tensorflow': ['machine learning engineer', 'data scientist'],
    'pytorch': ['machine learning engineer', 'data scientist'],
    'pandas': ['data analyst', 'data scientist'],
    'tableau': ['data analyst', 'business intelligence analyst'],
    'power bi': ['data analyst', 'business analyst'],
    
    # DevOps & Cloud
    'aws': ['devops engineer', 'cloud engineer', 'backend engineer'],
    'azure': ['devops engineer', 'cloud engineer'],
    'docker': ['devops engineer', 'backend engineer'],
    'kubernetes': ['devops engineer', 'cloud engineer'],
    'jenkins': ['devops engineer', 'ci/cd engineer'],
    
    # Other
    'c++': ['software engineer', 'systems engineer'],
    'c#': ['software engineer', '.net developer'],
    'go': ['backend engineer', 'systems engineer'],
    'rust': ['systems engineer', 'backend engineer'],
}

# Determine job types to search based on student skills
job_types_to_search = set()

for skill, count in skill_counts.most_common():
    if skill in SKILL_TO_JOB_MAPPING:
        job_types_to_search.update(SKILL_TO_JOB_MAPPING[skill])

# Add generic searches
job_types_to_search.add('software engineer')
job_types_to_search.add('entry level developer')

# Convert to list and add "entry level" qualifier
search_queries = [f"{job_type} entry level" for job_type in list(job_types_to_search)[:15]]  # Limit to 15 searches

print()
print("🎯 Detected job types to search based on your students:")
print("-" * 70)
for i, query in enumerate(search_queries, 1):
    print(f"   {i}. {query}")

print()
print(f"📝 Will search {len(search_queries)} different job types")
print()

proceed = input("Continue with smart scraping? (y/n): ").lower()

if proceed != 'y':
    print("Cancelled.")
    db.close()
    exit()

print()
print("=" * 70)
print("🚀 STARTING SMART SCRAPING")
print("=" * 70)
print()

LOCATION = "United States"
all_jobs = []

for query_index, keywords in enumerate(search_queries, 1):
    print(f"[{query_index}/{len(search_queries)}] {keywords}")
    
    url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={keywords.replace(' ', '%20')}&location={LOCATION.replace(' ', '%20')}&f_E=2&start=0"
    
    try:
        response = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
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
                        
                        # Avoid duplicates
                        if not any(j['url'] == link for j in all_jobs):
                            all_jobs.append({
                                'title': title,
                                'company': company,
                                'location': location,
                                'url': link,
                                'search_term': keywords
                            })
                            found += 1
                        
                except:
                    continue
            
            print(f"   ✅ Found {found} unique jobs")
        else:
            print(f"   ⚠️  HTTP {response.status_code}")
        
        # Be polite
        time.sleep(2)
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

print()
print("=" * 70)
print(f"✅ TOTAL: {len(all_jobs)} unique jobs found!")
print("=" * 70)
print()

if all_jobs:
    print("📋 Sample jobs found:")
    print("-" * 70)
    
    for i, job in enumerate(all_jobs[:10], 1):
        print(f"\n{i}. {job['title']}")
        print(f"   🏢 {job['company']}")
        print(f"   📍 {job['location']}")
        print(f"   🎯 {job['search_term']}")
    
    print()
    print("-" * 70)
    print()
    
    save = input("💾 Save these jobs to database? (y/n): ").lower()
    
    if save == 'y':
        # Get or create company
        company = db.query(Company).filter(Company.name == "Smart Scraper").first()
        if not company:
            company = Company(
                name="Smart Scraper",
                career_page_url="https://linkedin.com,https://indeed.com",
                scraper_type="smart",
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
                    description=f"Position at {job_data['company']}. Search: {job_data['search_term']}",
                    url=job_data['url'],
                    location=job_data['location'],
                    job_type="Full-time",
                    accepts_fresh_graduates=True,
                    is_active=True,
                    scraped_at=datetime.utcnow(),
                    raw_data={'search_term': job_data['search_term']}
                )
                db.add(job)
                saved += 1
        
        db.commit()
        
        print(f"\n✅ Saved {saved} new jobs!")
        print()
        print("🎯 Next steps:")
        print("   1. Run matching: python3 run_pipeline.py --match-only")
        print("   2. Check students:")
        
        for i, student in enumerate(students[:5], 1):
            print(f"      Student {i} ({student.email}): http://localhost:8000/students/{student.id}/matches")
        
        print()
        print("📊 Jobs will be matched to all students based on their skills!")

else:
    print("❌ No jobs found")

db.close()

print()
print("=" * 70)
print()
print("💡 TIP: Run this weekly to keep jobs fresh!")
print("   The scraper automatically adapts as you add more students.")
print()

