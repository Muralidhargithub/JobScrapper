# 🚀 Quick Start Guide

Get your Hidden Job Board Scraper up and running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- pip (Python package manager)
- Chrome browser (for Selenium scraping)

## Step-by-Step Setup

### 1. Install Dependencies

```bash
# Create and activate virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add:
- **OpenAI API Key** (required for AI matching): Get from https://platform.openai.com/
- **SendGrid API Key** (for emails): Get from https://sendgrid.com/
- **Twilio Credentials** (for WhatsApp, optional): Get from https://www.twilio.com/

### 3. Initialize Database

```bash
python -c "from database import init_db; init_db()"
```

### 4. Add Companies to Scrape

```bash
python init_companies.py
```

This adds 50+ popular tech companies including Google, Microsoft, Amazon, Meta, Stripe, etc.

### 5. Test the System

Run a quick test without scraping:

```bash
python example_usage.py
```

Or run the full workflow (includes actual scraping):

```bash
python example_usage.py full
```

### 6. Start the API Server

```bash
python api.py
```

Visit http://localhost:8000/docs to see the interactive API documentation.

## Using the System

### Register a Student

```bash
curl -X POST "http://localhost:8000/students/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@university.edu",
    "name": "Jane Doe",
    "university": "Stanford",
    "graduation_year": 2025,
    "gpa": 3.8,
    "major": "Computer Science",
    "skills": ["Python", "JavaScript", "React", "SQL"],
    "preferred_locations": ["San Francisco", "Remote"],
    "notification_email": true
  }'
```

### Run the Complete Pipeline

Manually trigger scraping, matching, and notifications:

```bash
python run_pipeline.py
```

Options:
- `--scrape-only`: Only scrape jobs
- `--match-only`: Only run AI matching
- `--notify-only`: Only send notifications
- `--limit 5`: Limit to 5 companies (for testing)

### Automated Daily Runs

The system automatically runs daily at 8:00 AM when the API server is running. The scheduler handles:

1. **Scraping** all company career pages
2. **Matching** jobs to student profiles using AI
3. **Notifying** students via email/WhatsApp

## Project Structure

```
MCP learn/
├── api.py                    # FastAPI REST API
├── config.py                 # Configuration settings
├── database.py               # Database models (SQLAlchemy)
├── ai_matcher.py             # AI-powered matching engine
├── notifications.py          # Email & WhatsApp notifications
├── scheduler.py              # Automated task scheduling
│
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py       # Base scraper class
│   └── scraper_manager.py    # Scraper orchestration
│
├── init_companies.py         # Initialize company database
├── example_usage.py          # Usage examples
├── run_pipeline.py           # Manual pipeline execution
├── start.sh                  # Automated setup script
│
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore
├── README.md                 # Full documentation
└── QUICKSTART.md            # This file
```

## API Endpoints Quick Reference

### Students
- `POST /students/` - Register new student
- `GET /students/{id}` - Get student profile
- `GET /students/email/{email}` - Get student by email
- `PUT /students/{id}` - Update student profile
- `GET /students/{id}/matches` - Get job matches

### Jobs & Companies
- `GET /jobs/` - List all jobs
- `GET /companies/` - List all companies
- `POST /companies/` - Add new company

### Admin
- `POST /admin/scrape-now` - Trigger scraping
- `POST /admin/match-now` - Trigger matching
- `POST /admin/notify-now` - Send notifications
- `POST /admin/run-pipeline` - Run complete pipeline
- `GET /stats` - System statistics

## Common Tasks

### Add a New Company

```python
from scrapers.scraper_manager import ScraperManager

manager = ScraperManager()
manager.add_company(
    name="Company Name",
    career_page_url="https://company.com/careers",
    scraper_type="general"
)
```

### View Database

```bash
sqlite3 job_scraper.db
# SQL commands:
# SELECT * FROM students;
# SELECT * FROM jobs LIMIT 10;
# SELECT * FROM job_matches ORDER BY overall_score DESC LIMIT 10;
```

### Check Logs

The application logs important events to the console. For production, redirect to a file:

```bash
python api.py > app.log 2>&1 &
```

## Troubleshooting

### "ChromeDriver not found" error

Install ChromeDriver:
```bash
# macOS
brew install chromedriver

# Linux
sudo apt-get install chromium-chromedriver

# Windows
# Download from https://chromedriver.chromium.org/
```

### "No module named 'xyz'" error

Install dependencies:
```bash
pip install -r requirements.txt
```

### Scraping returns 0 jobs

Some causes:
- Website structure changed (update selectors in base_scraper.py)
- Rate limiting (add delays in config.py)
- Site blocks automation (try different user agent)

### No email notifications

Check:
1. SendGrid API key is valid in `.env`
2. From email is verified in SendGrid
3. Check spam folder
4. Student has `notification_email: true`

### AI matching not working

Check:
1. OpenAI API key is valid in `.env`
2. API has available credits
3. Falls back to rule-based matching if OpenAI fails

## Next Steps

1. ✅ **Customize companies**: Add companies relevant to your field
2. ✅ **Improve scrapers**: Add specialized scrapers for common ATS platforms
3. ✅ **Tune matching**: Adjust scoring weights in `ai_matcher.py`
4. ✅ **Monitor performance**: Check logs and database regularly
5. ✅ **Deploy**: Consider deploying on AWS, Heroku, or DigitalOcean

## Production Deployment

For production use:

1. **Use PostgreSQL** instead of SQLite
2. **Add authentication** to API endpoints
3. **Set up monitoring** (Sentry, DataDog, etc.)
4. **Use environment-specific configs**
5. **Set up proper logging**
6. **Add rate limiting** on API
7. **Use Redis** for Celery task queue
8. **Deploy behind nginx** with SSL

Example production `.env`:

```env
DATABASE_URL=postgresql://user:pass@host:5432/jobscraper
OPENAI_API_KEY=sk-...
SENDGRID_API_KEY=SG...
REDIS_URL=redis://host:6379/0
```

## Getting Help

- 📖 See `README.md` for detailed documentation
- 🐛 Check logs for error messages
- 💬 Create an issue if you find bugs
- 📧 Contact maintainers for questions

---

**Happy job hunting! 🎯**

