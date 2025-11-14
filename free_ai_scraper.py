#!/usr/bin/env python3
"""
FREE AI-LIKE SMART SCRAPER
Uses Ollama (free, local AI) to determine job searches

NO API COSTS! Runs 100% locally on your machine!
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company, Student
from datetime import datetime
import time
import json

print("=" * 70)
print("🆓 FREE AI-POWERED JOB SCRAPER (Using Local AI)")
print("=" * 70)
print()

# Check if Ollama is installed
print("🔍 Checking for Ollama (free local AI)...")
try:
    ollama_response = requests.get('http://localhost:11434/api/tags', timeout=2)
    if ollama_response.status_code == 200:
        print("✅ Ollama detected!")
        use_ollama = True
    else:
        use_ollama = False
except:
    print("⚠️  Ollama not found")
    print()
    print("💡 Want to use FREE local AI?")
    print("   Install Ollama:")
    print("   1. Visit: https://ollama.ai")
    print("   2. Download and install")
    print("   3. Run: ollama pull llama2")
    print()
    print("   Then run this script again!")
    print()
    use_ollama = False

print()

# Initialize database
db = SessionLocal()
students = db.query(Student).filter(Student.is_active == True).all()

if not students:
    print("❌ No students found!")
    db.close()
    exit()

print(f"📊 {len(students)} students registered")
print()

# Collect skills
all_skills = set()
for student in students:
    if student.skills:
        all_skills.update([s.lower() for s in student.skills])

skill_list = sorted(list(all_skills))
print(f"🎯 {len(skill_list)} unique skills: {', '.join(skill_list[:8])}...")
print()

if use_ollama:
    print("🤖 Using FREE local AI to determine job searches...")
    print()
    
    prompt = f"""Given these student skills: {', '.join(skill_list)}

List 10-12 specific entry-level job titles to search for. Be specific and practical.

Return ONLY a JSON array like: ["python developer entry level", "frontend engineer entry level"]"""

    try:
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': 'llama2',
                'prompt': prompt,
                'stream': False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()['response']
            
            # Try to extract JSON
            if '[' in result and ']' in result:
                json_str = result[result.index('['):result.rindex(']')+1]
                search_queries = json.loads(json_str)
                
                print("✅ AI generated these searches:")
                for i, q in enumerate(search_queries, 1):
                    print(f"   {i}. {q}")
            else:
                search_queries = None
        else:
            search_queries = None
            
    except Exception as e:
        print(f"⚠️  AI error: {str(e)[:50]}")
        search_queries = None
else:
    search_queries = None

# Fallback: Enhanced rule-based (still smart!)
if not search_queries:
    print("🧠 Using enhanced rule-based detection (FREE & effective!)...")
    print()
    
    # Build search queries intelligently
    search_queries = set()
    
    # Direct skill → job mapping
    skill_to_job = {
        'python': 'python developer entry level',
        'java': 'java developer entry level',
        'javascript': 'javascript developer entry level',
        'react': 'react developer entry level',
        'node.js': 'node.js developer entry level',
        'swift': 'ios developer entry level',
        'kotlin': 'android developer entry level',
        'sql': 'data analyst entry level',
        'tableau': 'data analyst entry level',
        'aws': 'cloud engineer entry level',
        'docker': 'devops engineer entry level',
    }
    
    for skill in all_skills:
        if skill in skill_to_job:
            search_queries.add(skill_to_job[skill])
    
    # Category-based
    if any(s in all_skills for s in ['python', 'java', 'c++', 'go']):
        search_queries.add('backend developer entry level')
        search_queries.add('software engineer entry level')
    
    if any(s in all_skills for s in ['react', 'vue', 'angular', 'javascript']):
        search_queries.add('frontend developer entry level')
        search_queries.add('web developer entry level')
    
    if any(s in all_skills for s in ['swift', 'ios', 'kotlin', 'android', 'flutter']):
        search_queries.add('mobile developer entry level')
    
    if any(s in all_skills for s in ['sql', 'pandas', 'excel', 'tableau']):
        search_queries.add('data analyst entry level')
        search_queries.add('business analyst entry level')
    
    if any(s in all_skills for s in ['machine learning', 'tensorflow', 'pytorch']):
        search_queries.add('machine learning engineer entry level')
        search_queries.add('data scientist entry level')
    
    # Always include
    search_queries.add('software engineer entry level')
    search_queries.add('junior developer')
    
    search_queries = list(search_queries)[:15]
    
    print("🎯 Detected searches:")
    for i, q in enumerate(search_queries, 1):
        print(f"   {i}. {q}")

print()
proceed = input("Start scraping? (y/n): ").lower()

if proceed != 'y':
    db.close()
    exit()

print()
print("=" * 70)
print("🚀 SCRAPING JOBS")
print("=" * 70)
print()

all_jobs = []

for i, query in enumerate(search_queries, 1):
    print(f"[{i}/{len(search_queries)}] {query}")
    
    url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={query.replace(' ', '%20')}&location=United%20States&f_E=2&start=0"
    
    try:
        r = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }, timeout=10)
        
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, 'html.parser')
            cards = soup.find_all('li')
            
            found = 0
            for card in cards:
                try:
                    title = card.find('h3', class_='base-search-card__title')
                    company = card.find('h4', class_='base-search-card__subtitle')
                    location = card.find('span', class_='job-search-card__location')
                    link = card.find('a', class_='base-card__full-link')
                    
                    if title and link:
                        url = link.get('href', '').split('?')[0]
                        if not any(j['url'] == url for j in all_jobs):
                            all_jobs.append({
                                'title': title.get_text(strip=True),
                                'company': company.get_text(strip=True) if company else 'Unknown',
                                'location': location.get_text(strip=True) if location else 'Not specified',
                                'url': url,
                                'query': query
                            })
                            found += 1
                except:
                    continue
            
            print(f"   ✅ {found} jobs")
        else:
            print(f"   ⚠️  {r.status_code}")
        
        time.sleep(2)
    except Exception as e:
        print(f"   ❌ {str(e)[:40]}")

print()
print("=" * 70)
print(f"✅ {len(all_jobs)} unique jobs!")
print("=" * 70)
print()

if all_jobs:
    for i, j in enumerate(all_jobs[:5], 1):
        print(f"{i}. {j['title']} @ {j['company']}")
    
    print()
    save = input("Save? (y/n): ").lower()
    
    if save == 'y':
        company = db.query(Company).filter(Company.name == "Free AI Scraper").first()
        if not company:
            company = Company(
                name="Free AI Scraper",
                career_page_url="https://linkedin.com",
                scraper_type="free_ai",
                is_active=True
            )
            db.add(company)
            db.commit()
            db.refresh(company)
        
        saved = 0
        for j in all_jobs:
            if not db.query(Job).filter(Job.url == j['url']).first() and j['url']:
                job = Job(
                    company_id=company.id,
                    title=j['title'],
                    description=f"Position at {j['company']}",
                    url=j['url'],
                    location=j['location'],
                    job_type="Full-time",
                    accepts_fresh_graduates=True,
                    is_active=True,
                    scraped_at=datetime.utcnow()
                )
                db.add(job)
                saved += 1
        
        db.commit()
        print(f"\n✅ Saved {saved} jobs!")
        print("\n🎯 Next: python3 run_pipeline.py --match-only")

db.close()

