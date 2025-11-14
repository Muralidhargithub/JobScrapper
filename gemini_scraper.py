#!/usr/bin/env python3
"""
GEMINI AI SCRAPER - 100% FREE!
Uses Google Gemini AI (free tier: 1500 requests/day!)

Much better than OpenAI for FREE use!
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company, Student
from datetime import datetime
import time
import json
import os

print("=" * 70)
print("🤖 GEMINI AI-POWERED JOB SCRAPER (FREE!)")
print("=" * 70)
print()

# Check for Gemini API key
gemini_api_key = os.getenv('GEMINI_API_KEY')

if not gemini_api_key:
    print("❌ No Gemini API key found!")
    print()
    print("🎁 GET YOUR FREE GEMINI API KEY:")
    print("   1. Visit: https://makersuite.google.com/app/apikey")
    print("   2. Click 'Get API Key'")
    print("   3. Copy your key")
    print()
    print("   Then run:")
    print("   export GEMINI_API_KEY='your-key-here'")
    print("   python3 gemini_scraper.py")
    print()
    print("💡 Gemini Free Tier:")
    print("   ✅ 1,500 requests/day FREE")
    print("   ✅ 1 million/month FREE")
    print("   ✅ No credit card needed!")
    print()
    exit()

print("✅ Gemini API key detected!")
print()

# Initialize database
db = SessionLocal()
students = db.query(Student).filter(Student.is_active == True).all()

if not students:
    print("❌ No students found!")
    print("   Visit: http://localhost:8000/register")
    db.close()
    exit()

print(f"📊 Found {len(students)} registered students")
print()

# Collect all unique skills
all_skills = set()
for student in students:
    if student.skills:
        all_skills.update([skill.lower() for skill in student.skills])

skill_list = sorted(list(all_skills))

print(f"🎯 {len(skill_list)} unique skills detected")
print(f"   {', '.join(skill_list[:10])}")
if len(skill_list) > 10:
    print(f"   ...and {len(skill_list) - 10} more")
print()

# Use Gemini AI to determine job searches
print("🤖 Asking Gemini AI to analyze skills...")
print()

prompt = f"""Given these technical skills that students have: {', '.join(skill_list)}

Generate a list of 12-15 specific job search queries for entry-level positions that would be most relevant.

Requirements:
- Focus on entry-level positions
- Be specific with job titles (e.g., "Python Backend Developer" not just "Developer")
- Cover the breadth of skills provided
- Include both specific roles and broader categories

Return ONLY a valid JSON array of strings, nothing else.
Example format: ["python backend developer entry level", "react frontend developer entry level"]"""

try:
    # Call Gemini API
    response = requests.post(
        f'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-001:generateContent?key={gemini_api_key}',
        headers={'Content-Type': 'application/json'},
        json={
            'contents': [{
                'parts': [{
                    'text': prompt
                }]
            }]
        },
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        
        # Extract text from Gemini response
        if 'candidates' in result and len(result['candidates']) > 0:
            content = result['candidates'][0]['content']['parts'][0]['text']
            
            # Parse JSON from response
            # Remove markdown code blocks if present
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            # Extract JSON array
            if '[' in content and ']' in content:
                json_str = content[content.index('['):content.rindex(']')+1]
                search_queries = json.loads(json_str)
                
                print("✅ Gemini AI suggested these job searches:")
                print("-" * 70)
                for i, query in enumerate(search_queries, 1):
                    print(f"   {i}. {query}")
                print()
                
            else:
                print("⚠️  Could not parse Gemini response")
                search_queries = None
        else:
            print("⚠️  Unexpected Gemini response format")
            search_queries = None
    
    elif response.status_code == 429:
        print("⚠️  Rate limit reached (1500/day)")
        print("   Try again tomorrow or use smart_scraper.py")
        search_queries = None
    
    else:
        print(f"⚠️  Gemini API error: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        search_queries = None

except Exception as e:
    print(f"⚠️  Error calling Gemini: {str(e)}")
    search_queries = None

# Fallback to rule-based if AI fails
if not search_queries:
    print()
    print("🧠 Falling back to smart rule-based approach...")
    print()
    
    search_queries = set()
    
    # Smart mappings
    if any(s in all_skills for s in ['python', 'django', 'flask', 'fastapi']):
        search_queries.update(['python developer entry level', 'python backend engineer entry level'])
    
    if any(s in all_skills for s in ['java', 'spring', 'spring boot']):
        search_queries.update(['java developer entry level', 'java backend engineer entry level'])
    
    if any(s in all_skills for s in ['javascript', 'react', 'vue', 'angular']):
        search_queries.update(['frontend developer entry level', 'javascript developer entry level'])
    
    if any(s in all_skills for s in ['node.js', 'express']):
        search_queries.add('node.js developer entry level')
    
    if any(s in all_skills for s in ['swift', 'ios', 'swiftui']):
        search_queries.add('ios developer entry level')
    
    if any(s in all_skills for s in ['kotlin', 'android']):
        search_queries.add('android developer entry level')
    
    if any(s in all_skills for s in ['sql', 'pandas', 'tableau', 'excel']):
        search_queries.update(['data analyst entry level', 'business analyst entry level'])
    
    if any(s in all_skills for s in ['machine learning', 'tensorflow', 'pytorch', 'scikit-learn']):
        search_queries.update(['machine learning engineer entry level', 'data scientist entry level'])
    
    if any(s in all_skills for s in ['aws', 'azure', 'gcp', 'docker', 'kubernetes']):
        search_queries.update(['devops engineer entry level', 'cloud engineer entry level'])
    
    # Always include
    search_queries.update(['software engineer entry level', 'junior developer'])
    
    search_queries = list(search_queries)[:15]
    
    print("🎯 Generated searches:")
    for i, q in enumerate(search_queries, 1):
        print(f"   {i}. {q}")
    print()

print()
proceed = input("Continue with scraping? (y/n): ").lower()

if proceed != 'y':
    print("Cancelled.")
    db.close()
    exit()

print()
print("=" * 70)
print("🚀 STARTING JOB SCRAPING")
print("=" * 70)
print()

LOCATION = "United States"
all_jobs = []

for query_index, keywords in enumerate(search_queries, 1):
    print(f"[{query_index}/{len(search_queries)}] {keywords}")
    
    url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={keywords.replace(' ', '%20')}&location={LOCATION.replace(' ', '%20')}&f_E=2,3,4&start=0"
    
    try:
        r = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }, timeout=10)
        
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, 'html.parser')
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
            
            print(f"   ✅ {found} unique jobs")
        else:
            print(f"   ⚠️  HTTP {r.status_code}")
        
        time.sleep(2)  # Be polite
        
    except Exception as e:
        print(f"   ❌ {str(e)[:50]}")

print()
print("=" * 70)
print(f"✅ TOTAL: {len(all_jobs)} unique jobs found!")
print("=" * 70)
print()

if all_jobs:
    print("📋 Sample jobs found:")
    print("-" * 70)
    
    for i, job in enumerate(all_jobs[:8], 1):
        print(f"\n{i}. {job['title']}")
        print(f"   🏢 {job['company']}")
        print(f"   📍 {job['location']}")
    
    print()
    print("-" * 70)
    print()
    
    save = input("💾 Save these jobs to database? (y/n): ").lower()
    
    if save == 'y':
        company = db.query(Company).filter(Company.name == "Gemini AI Scraper").first()
        if not company:
            company = Company(
                name="Gemini AI Scraper",
                career_page_url="https://linkedin.com",
                scraper_type="gemini_ai",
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
                    description=f"Position at {job_data['company']}. View on LinkedIn for details.",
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
        
        print(f"\n✅ Saved {saved} new jobs to database!")
        print()
        print("🎯 Next steps:")
        print("   1. Run matching: python3 run_pipeline.py --match-only")
        print("   2. Check results: http://localhost:8000/students/1/matches")
        print()

else:
    print("❌ No jobs found")
    print()

db.close()
print("=" * 70)
print()
print("💡 Gemini API is FREE! Use it daily!")
print("   Free tier: 1,500 requests/day")
print()

