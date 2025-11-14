# Hidden Job Board Scraper + AI Matcher

An intelligent job scraping and matching system that helps final-year students discover hidden job opportunities posted directly on company career pages (bypassing LinkedIn/Indeed).

## 🎯 Features

- **Automated Job Scraping**: Daily scrapes 1000+ company career pages
- **AI-Powered Matching**: Uses GPT-4 to intelligently match jobs to student profiles
- **Multi-Channel Notifications**: Sends daily summaries via Email and WhatsApp
- **Smart Filtering**: Focuses on entry-level, graduate, and student-friendly positions
- **RESTful API**: Complete API for student registration and job browsing
- **Scheduled Tasks**: Automated daily pipeline (scrape → match → notify)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to project directory
cd "MCP learn"

# Install dependencies
pip install -r requirements.txt

# For Selenium web scraping, you also need ChromeDriver:
# macOS: brew install chromedriver
# Linux: apt-get install chromium-chromedriver
# Windows: Download from https://chromedriver.chromium.org/
```

### 2. Configuration

Create a `.env` file with your API keys:

```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required configuration:
- `OPENAI_API_KEY`: For AI matching (get from https://platform.openai.com/)
- `SENDGRID_API_KEY`: For email notifications (get from https://sendgrid.com/)
- `TWILIO_ACCOUNT_SID` & `TWILIO_AUTH_TOKEN`: For WhatsApp (get from https://www.twilio.com/)

### 3. Initialize Database

```bash
# Initialize database schema
python -c "from database import init_db; init_db()"

# Add companies to scrape
python init_companies.py
```

### 4. Run the Application

```bash
# Start the API server
python api.py

# Or use uvicorn directly
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: http://localhost:8000

API Documentation: http://localhost:8000/docs

### 5. Test the System

```bash
# Quick test
python example_usage.py

# Full workflow test (includes actual scraping)
python example_usage.py full
```

## 📚 API Endpoints

### Student Management

**Register a Student**
```bash
POST /students/
{
  "email": "student@university.edu",
  "name": "John Doe",
  "university": "MIT",
  "graduation_year": 2025,
  "gpa": 3.8,
  "major": "Computer Science",
  "skills": ["Python", "JavaScript", "React"],
  "preferred_locations": ["San Francisco", "Remote"],
  "preferred_job_types": ["Full-time", "Internship"],
  "notification_email": true
}
```

**Get Student Profile**
```bash
GET /students/{student_id}
GET /students/email/{email}
```

**Update Student Profile**
```bash
PUT /students/{student_id}
{
  "skills": ["Python", "JavaScript", "React", "Docker"],
  "gpa": 3.9
}
```

**Get Job Matches**
```bash
GET /students/{student_id}/matches?limit=20
```

### Job Browsing

**List All Jobs**
```bash
GET /jobs/?skip=0&limit=50
```

**List Companies**
```bash
GET /companies/
```

### Admin/Testing

**Trigger Scraping**
```bash
POST /admin/scrape-now
```

**Trigger Matching**
```bash
POST /admin/match-now
```

**Send Notifications**
```bash
POST /admin/notify-now
```

**Run Full Pipeline**
```bash
POST /admin/run-pipeline
```

**Get Statistics**
```bash
GET /stats
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Daily Scheduler                          │
│                   (Runs at 8:00 AM)                         │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
   ┌────────┐   ┌─────────┐   ┌──────────┐
   │Scraper │   │   AI    │   │Notifier  │
   │Manager │──▶│ Matcher │──▶│ Service  │
   └────────┘   └─────────┘   └──────────┘
        │             │             │
        ▼             ▼             ▼
   ┌────────────────────────────────────┐
   │          Database (SQLite)          │
   │  • Students  • Jobs  • Matches     │
   └────────────────────────────────────┘
```

### Components

1. **Scraper Manager** (`scrapers/`)
   - Base scraper with support for multiple ATS systems
   - Specialized scrapers for Greenhouse, Lever, etc.
   - Concurrent scraping with rate limiting

2. **AI Matcher** (`ai_matcher.py`)
   - GPT-4 powered job-student matching
   - Fallback rule-based matching
   - Component scores (skills, location, experience)

3. **Notification Service** (`notifications.py`)
   - Email via SendGrid (with beautiful HTML templates)
   - WhatsApp via Twilio
   - Configurable preferences per student

4. **Scheduler** (`scheduler.py`)
   - APScheduler for automated runs
   - Configurable timing (default: 8 AM daily)
   - Manual trigger capability

5. **REST API** (`api.py`)
   - FastAPI framework
   - Student CRUD operations
   - Job browsing and matching
   - Admin triggers

6. **Database** (`database.py`)
   - SQLAlchemy ORM
   - SQLite (easily upgradeable to PostgreSQL)
   - Tables: Students, Companies, Jobs, JobMatches

## 🔧 Advanced Usage

### Adding More Companies

```python
from scrapers.scraper_manager import ScraperManager

manager = ScraperManager()
manager.add_company(
    name="Your Company",
    career_page_url="https://company.com/careers",
    scraper_type="general"  # or "greenhouse", "lever"
)
```

### Custom Scraping Schedule

Edit `scheduler.py`:

```python
# Change from daily 8 AM to every 12 hours
self.scheduler.add_job(
    self.daily_pipeline,
    trigger=IntervalTrigger(hours=12),
    id='interval_pipeline'
)
```

### Using with PostgreSQL

Update `.env`:

```
DATABASE_URL=postgresql://user:password@localhost:5432/jobscraper
```

### Customizing Match Criteria

Edit `config.py`:

```python
min_match_score: float = 0.7  # Minimum score to notify (0-1)
max_jobs_per_user: int = 10   # Max jobs per notification
```

## 📊 Database Schema

### Students
- Profile info (name, email, university, GPA, major)
- Skills (JSON array)
- Preferences (locations, job types, salary)
- Resume text for AI matching
- Notification settings

### Companies
- Name and career page URL
- Scraper type (general, greenhouse, lever)
- Last scraped timestamp
- Active/inactive status

### Jobs
- Title, description, URL
- Location, job type, salary range
- Student-friendly flags
- Raw scraped data (JSON)
- Scraped timestamp

### JobMatches
- Student-Job relationship
- AI-generated scores (overall, skills, location, experience)
- Match reasoning (explanation)
- Notification status

## 🎨 Email Template

The system sends beautifully formatted HTML emails with:
- Gradient header design
- Color-coded match scores
- Job details and reasoning
- Direct "Apply Now" buttons

## 🔒 Security Considerations

- Store API keys in `.env` (never commit)
- Use environment variables in production
- Rate limit scraping to respect robots.txt
- Add authentication for production API
- Consider GDPR compliance for EU students

## 🚧 Future Enhancements

- [ ] Add more ATS integrations (Workday, Jobvite, etc.)
- [ ] Machine learning for improving match accuracy
- [ ] Student feedback loop (applied/rejected/interviewed)
- [ ] Chrome extension for one-click job saving
- [ ] Mobile app for notifications
- [ ] Resume parsing with OpenAI
- [ ] Interview preparation suggestions
- [ ] Salary negotiation insights
- [ ] Job trend analytics dashboard

## 🤝 Contributing

This is a learning project but contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - feel free to use for your own projects!

## 🐛 Troubleshooting

**Scraping errors?**
- Check if ChromeDriver is installed
- Some sites may block automated access
- Try adding delays between requests

**No AI matches?**
- Verify OpenAI API key is set
- Check if jobs were actually scraped
- Lower `min_match_score` in config

**Notifications not sending?**
- Verify SendGrid/Twilio credentials
- Check email is not in spam
- Ensure phone number format is correct (+1234567890)

## 📧 Support

For questions or issues, create an issue in the repository or contact the maintainers.

---

**Built with ❤️ to help students find their dream jobs!**

