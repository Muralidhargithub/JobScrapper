#!/usr/bin/env python3
"""
AI-POWERED SMART SCRAPER
Uses AI to dynamically determine what jobs to search based on student skills

This is TRULY dynamic - works with ANY skills, even ones we've never seen!
"""

import requests
from bs4 import BeautifulSoup
from database import SessionLocal, Job, Company, Student
from datetime import datetime
import time
from collections import Counter
import json
import os

print("=" * 70)
print("🤖 AI-POWERED SMART JOB SCRAPER")
print("=" * 70)
print()

# Initialize database
db = SessionLocal()

# Get all students
students = db.query(Student).filter(Student.is_active == True).all()

if not students:
    print("❌ No students found! Register students first.")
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

print(f"🎯 Unique skills across all students: {len(skill_list)}")
print(f"   Sample: {', '.join(skill_list[:10])}")
if len(skill_list) > 10:
    print(f"   ...and {len(skill_list) - 10} more")
print()

# Check if OpenAI API key is available
openai_api_key = os.getenv('OPENAI_API_KEY')

if openai_api_key:
    print("✅ OpenAI API detected - Using AI for intelligent job search")
    print()
    
    # Use OpenAI to determine job types
    print("🤖 Asking AI to analyze skills and suggest job searches...")
    print()
    
    prompt = f"""Given these skills that students have: {', '.join(skill_list)}

Generate a list of job search queries that would be most relevant for entry-level positions.

Requirements:
- Return 10-15 specific job search queries
- Focus on entry-level positions
- Cover the breadth of skills provided
- Be specific (e.g., "Python Backend Developer" not just "Developer")
- Include both specific roles and broader categories

Return ONLY a JSON array of strings, nothing else.
Example format: ["python backend developer entry level", "react frontend developer entry level"]
"""
    
    try:
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {openai_api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'gpt-4',
                'messages': [
                    {'role': 'system', 'content': 'You are a job market expert who understands how to match skills to job titles. Always respond with valid JSON only.'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 500
            },
            timeout=30
        )
        
        if response.status_code == 200:
            ai_response = response.json()
            content = ai_response['choices'][0]['message']['content'].strip()
            
            # Parse JSON response
            # Remove markdown code blocks if present
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            search_queries = json.loads(content)
            
            print("✅ AI suggested these job searches:")
            print("-" * 70)
            for i, query in enumerate(search_queries, 1):
                print(f"   {i}. {query}")
            print()
            
        else:
            print(f"⚠️  OpenAI API error (status {response.status_code})")
            print("   Falling back to rule-based approach...")
            search_queries = None
            
    except Exception as e:
        print(f"⚠️  AI error: {str(e)}")
        print("   Falling back to rule-based approach...")
        search_queries = None

else:
    print("⚠️  No OpenAI API key found")
    print("   Using FREE rule-based approach (still pretty smart!)")
    search_queries = None

# Fallback: Rule-based approach (FREE)
if not search_queries:
    print()
    print("🧠 Using intelligent rule-based job detection...")
    print()
    
    # Categorize skills
    categories = {
        'web_frontend': ['react', 'vue', 'angular', 'javascript', 'typescript', 'html', 'css', 'frontend'],
        'web_backend': ['python', 'java', 'node.js', 'ruby', 'php', 'go', 'backend', 'api'],
        'mobile': ['swift', 'ios', 'kotlin', 'android', 'react native', 'flutter', 'mobile'],
        'data': ['sql', 'pandas', 'numpy', 'data analysis', 'tableau', 'power bi', 'excel'],
        'ai_ml': ['machine learning', 'tensorflow', 'pytorch', 'deep learning', 'ai', 'ml'],
        'devops': ['docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'devops', 'cloud'],
        'database': ['mongodb', 'postgresql', 'mysql', 'sql server', 'redis', 'database'],
    }
    
    detected_categories = set()
    for category, keywords in categories.items():
        if any(keyword in all_skills for keyword in keywords):
            detected_categories.add(category)
    
    # Generate search queries based on categories
    search_queries = []
    
    if 'web_frontend' in detected_categories:
        search_queries.extend([
            'frontend developer entry level',
            'react developer entry level',
            'web developer entry level'
        ])
    
    if 'web_backend' in detected_categories:
        search_queries.extend([
            'backend developer entry level',
            'software engineer entry level',
            'python developer entry level'
        ])
    
    if 'mobile' in detected_categories:
        search_queries.extend([
            'mobile developer entry level',
            'ios developer entry level',
            'android developer entry level'
        ])
    
    if 'data' in detected_categories:
        search_queries.extend([
            'data analyst entry level',
            'business analyst entry level'
        ])
    
    if 'ai_ml' in detected_categories:
        search_queries.extend([
            'machine learning engineer entry level',
            'data scientist entry level'
        ])
    
    if 'devops' in detected_categories:
        search_queries.extend([
            'devops engineer entry level',
            'cloud engineer entry level'
        ])
    
    # Always include generic searches
    search_queries.extend([
        'software engineer entry level',
        'junior developer'
    ])
    
    # Remove duplicates
    search_queries = list(dict.fromkeys(search_queries))[:15]
    
    print("🎯 Detected job searches:")
    print("-" * 70)
    for i, query in enumerate(search_queries, 1):
        print(f"   {i}. {query}")
    print()

print()
proceed = input("Continue with scraping? (y/n): ").lower()

if proceed != 'y':
    print("Cancelled.")
    db.close()
    exit()

print()
print("=" * 70)
print("🚀 STARTING INTELLIGENT JOB SCRAPING")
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
            
            print(f"   ✅ {found} unique jobs")
        else:
            print(f"   ⚠️  HTTP {response.status_code}")
        
        time.sleep(2)  # Be polite
        
    except Exception as e:
        print(f"   ❌ {str(e)[:50]}")

print()
print("=" * 70)
print(f"✅ TOTAL: {len(all_jobs)} unique jobs found!")
print("=" * 70)
print()

if all_jobs:
    print("📋 Sample jobs:")
    print("-" * 70)
    
    for i, job in enumerate(all_jobs[:8], 1):
        print(f"\n{i}. {job['title']}")
        print(f"   🏢 {job['company']}")
        print(f"   📍 {job['location']}")
    
    print()
    print("-" * 70)
    print()
    
    save = input("💾 Save to database? (y/n): ").lower()
    
    if save == 'y':
        company = db.query(Company).filter(Company.name == "AI Smart Scraper").first()
        if not company:
            company = Company(
                name="AI Smart Scraper",
                career_page_url="https://linkedin.com",
                scraper_type="ai",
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
                    description=f"Position at {job_data['company']}",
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
        print("🎯 Next: python3 run_pipeline.py --match-only")
        print()

else:
    print("❌ No jobs found")

db.close()
print("=" * 70)

