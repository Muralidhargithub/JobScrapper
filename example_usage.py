"""
Example usage script demonstrating how to use the job scraper system
"""

from database import init_db, SessionLocal, Student, Company
from scrapers.scraper_manager import ScraperManager
from ai_matcher import AIJobMatcher
from notifications import NotificationService


def example_workflow():
    """Demonstrate complete workflow"""
    
    # 1. Initialize database
    print("1. Initializing database...")
    init_db()
    db = SessionLocal()
    
    # 2. Add a student
    print("\n2. Creating student profile...")
    student = Student(
        email="john.doe@university.edu",
        name="John Doe",
        phone="+1234567890",
        university="MIT",
        graduation_year=2025,
        gpa=3.8,
        major="Computer Science",
        skills=[
            "Python", "JavaScript", "React", "Node.js", 
            "SQL", "Git", "Docker", "AWS"
        ],
        preferred_locations=["San Francisco", "New York", "Remote"],
        preferred_job_types=["Full-time", "Internship"],
        minimum_salary=80000,
        resume_text="""
        Computer Science student at MIT with strong background in full-stack development.
        Experience building web applications using React and Node.js.
        Completed internship at a fintech startup where I built RESTful APIs.
        Strong problem-solving skills and passionate about AI/ML.
        """,
        experience="1 year internship experience in software development",
        notification_email=True,
        notification_whatsapp=False
    )
    
    db.add(student)
    db.commit()
    print(f"✓ Created student: {student.name} ({student.email})")
    
    # 3. Add companies
    print("\n3. Adding companies to scrape...")
    scraper_manager = ScraperManager()
    
    companies_to_add = [
        ("Google", "https://careers.google.com/jobs/results/", "general"),
        ("Stripe", "https://stripe.com/jobs/search", "general"),
        ("OpenAI", "https://openai.com/careers/", "general"),
    ]
    
    for name, url, scraper_type in companies_to_add:
        company = scraper_manager.add_company(name, url, scraper_type)
        if company:
            print(f"✓ Added: {name}")
    
    # 4. Scrape jobs (Note: This will take some time)
    print("\n4. Scraping jobs from companies...")
    print("(This may take a few minutes...)")
    summary = scraper_manager.scrape_all_companies(limit=3)  # Limit to 3 companies for demo
    print(f"✓ Scraped {summary['total_new_jobs']} new jobs from {summary['companies_scraped']} companies")
    
    # 5. Run AI matching
    print("\n5. Running AI job matching...")
    ai_matcher = AIJobMatcher()
    matches = ai_matcher.match_student_to_jobs(student, db, days_back=30)
    print(f"✓ Found {len(matches)} job matches for {student.name}")
    
    # Display top matches
    if matches:
        print("\nTop 3 Matches:")
        print("-" * 50)
        for i, match in enumerate(matches[:3], 1):
            job = match.job
            print(f"\n{i}. {job.title} at {job.company.name}")
            print(f"   Score: {int(match.overall_score * 100)}%")
            print(f"   Location: {job.location}")
            print(f"   URL: {job.url}")
            if match.match_reasoning:
                print(f"   Why: {match.match_reasoning[:100]}...")
    
    # 6. Send notifications (if configured)
    print("\n6. Sending notifications...")
    notification_service = NotificationService()
    
    if matches:
        results = notification_service.notify_student(student, matches[:5])
        
        if results['email']:
            print("✓ Email notification sent")
        else:
            print("✗ Email not configured or failed")
        
        if results['whatsapp']:
            print("✓ WhatsApp notification sent")
        else:
            print("✗ WhatsApp not configured or failed")
    else:
        print("No matches to notify")
    
    db.close()
    
    print("\n" + "=" * 50)
    print("Example workflow completed!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Add more companies using init_companies.py")
    print("2. Start the API server: python api.py")
    print("3. Configure .env file with API keys")
    print("4. The scheduler will run daily automatically")


def quick_test():
    """Quick test without actual scraping"""
    print("Quick Test Mode")
    print("=" * 50)
    
    # Initialize database
    init_db()
    db = SessionLocal()
    
    # Create test student
    student = Student(
        email="test@example.com",
        name="Test Student",
        university="Test University",
        graduation_year=2025,
        gpa=3.5,
        major="Computer Science",
        skills=["Python", "JavaScript", "React"],
        preferred_locations=["Remote"],
        notification_email=True
    )
    
    db.add(student)
    db.commit()
    
    print(f"✓ Created test student: {student.name}")
    print(f"✓ Student ID: {student.id}")
    
    # Check database
    student_count = db.query(Student).count()
    company_count = db.query(Company).count()
    
    print(f"\nDatabase Statistics:")
    print(f"  Students: {student_count}")
    print(f"  Companies: {company_count}")
    
    db.close()
    
    print("\n✓ Quick test completed successfully!")
    print("\nTo run full workflow, execute: python example_usage.py full")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "full":
        example_workflow()
    else:
        print("Running quick test. For full workflow, use: python example_usage.py full")
        print()
        quick_test()

