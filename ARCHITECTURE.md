# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL SERVICES                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────────────┐ │
│  │ OpenAI   │  │ SendGrid │  │ Twilio   │  │ Company Career     │ │
│  │ (GPT-4)  │  │ (Email)  │  │(WhatsApp)│  │ Pages (1000+)      │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬─────────────┘ │
└───────┼─────────────┼──────────────┼─────────────────┼──────────────┘
        │             │              │                 │
        │             │              │                 │
┌───────┼─────────────┼──────────────┼─────────────────┼──────────────┐
│       │             │              │                 │              │
│   ┌───▼────┐    ┌──▼───┐      ┌───▼───┐         ┌──▼──┐           │
│   │   AI   │    │Email │      │WhatsApp│        │ Web  │           │
│   │Matcher │    │Service│     │Service │        │Scraper│          │
│   └───┬────┘    └──┬───┘      └───┬───┘         └──┬──┘           │
│       │            │              │                 │              │
│       └────────────┴──────────────┴─────────────────┘              │
│                            │                                        │
│                    ┌───────▼────────┐                              │
│                    │   SCHEDULER    │                              │
│                    │  (APScheduler) │                              │
│                    │  Daily @ 8 AM  │                              │
│                    └───────┬────────┘                              │
│                            │                                        │
│       ┌────────────────────┼────────────────────┐                  │
│       │                    │                    │                  │
│   ┌───▼────┐        ┌──────▼──────┐      ┌─────▼──────┐           │
│   │Scraper │        │     AI      │      │Notification│           │
│   │Manager │───────▶│   Matcher   │─────▶│  Service   │           │
│   │        │ Jobs   │             │Matches│           │           │
│   └───┬────┘        └─────┬───────┘      └────┬───────┘           │
│       │                   │                   │                   │
│       │                   │                   │                   │
│   ┌───▼───────────────────▼───────────────────▼────────┐          │
│   │              DATABASE (SQLAlchemy)                  │          │
│   │  ┌──────────┐  ┌──────┐  ┌─────────┐  ┌─────────┐ │          │
│   │  │Companies │  │ Jobs │  │ Students│  │  Matches│ │          │
│   │  └──────────┘  └──────┘  └─────────┘  └─────────┘ │          │
│   └─────────────────────────────────────────────────────┘          │
│                            │                                        │
│                    ┌───────▼────────┐                              │
│                    │   FastAPI      │                              │
│                    │   REST API     │                              │
│                    │   Port: 8000   │                              │
│                    └───────┬────────┘                              │
│                            │                                        │
└────────────────────────────┼────────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   API Clients   │
                    │  (Web, Mobile)  │
                    └─────────────────┘
```

## Component Details

### 1. Web Scraper System

```
ScraperManager
    │
    ├─► GeneralScraper (default)
    │   └─► Extracts jobs from generic career pages
    │
    ├─► GreenhouseScraper
    │   └─► Specialized for Greenhouse.io ATS
    │
    └─► LeverScraper
        └─► Specialized for Lever.co ATS

Flow:
1. Fetch HTML/JSON from career page
2. Parse job listings with BeautifulSoup
3. Extract: title, description, location, URL
4. Filter for student-friendly keywords
5. Store in database (avoid duplicates)
```

### 2. AI Matching Engine

```
AIJobMatcher
    │
    ├─► create_student_profile_text()
    │   └─► Format: skills, GPA, experience, preferences
    │
    ├─► create_job_description_text()
    │   └─► Format: title, requirements, description
    │
    ├─► calculate_match_score()
    │   ├─► Send to GPT-4 with structured prompt
    │   ├─► Receive: overall_score, component_scores, reasoning
    │   └─► Fallback: rule_based_matching()
    │
    └─► match_student_to_jobs()
        └─► Filter: score >= min_match_score
```

**Matching Algorithm:**

```python
# GPT-4 evaluates:
1. Skills Match (40%)
   - Technical skills alignment
   - Soft skills fit
   - Domain knowledge

2. Location Match (20%)
   - Geographic preferences
   - Remote work options

3. Experience Match (25%)
   - Entry-level suitability
   - Graduation year alignment
   - GPA requirements

4. Cultural Fit (15%)
   - Career goals alignment
   - Company values match

→ Combined Score: 0.0 to 1.0
```

### 3. Notification System

```
NotificationService
    │
    ├─► format_job_matches_html()
    │   └─► Beautiful email template with gradients
    │
    ├─► format_job_matches_text()
    │   └─► Plain text for WhatsApp
    │
    ├─► send_email() [SendGrid]
    │   └─► HTML + "Apply Now" buttons
    │
    ├─► send_whatsapp() [Twilio]
    │   └─► Short summary + link
    │
    └─► send_daily_notifications()
        └─► Batch process all students
```

### 4. Scheduler

```
JobScraperScheduler
    │
    ├─► scrape_jobs_task()
    │   └─► Scrape all active companies
    │
    ├─► match_jobs_task()
    │   └─► Match jobs to all students
    │
    ├─► send_notifications_task()
    │   └─► Send to students with new matches
    │
    └─► daily_pipeline()
        └─► Run all three tasks in sequence
        
Schedule: Daily @ 8:00 AM (configurable)
```

### 5. REST API (FastAPI)

```
API Endpoints:

Student Management:
  POST   /students/              Create student
  GET    /students/{id}          Get student
  GET    /students/email/{email} Get by email
  PUT    /students/{id}          Update student
  GET    /students/{id}/matches  Get job matches

Job & Company:
  GET    /jobs/                  List jobs
  GET    /companies/             List companies
  POST   /companies/             Add company

Admin:
  POST   /admin/scrape-now       Trigger scraping
  POST   /admin/match-now        Trigger matching
  POST   /admin/notify-now       Send notifications
  POST   /admin/run-pipeline     Run full pipeline
  GET    /stats                  System statistics

Documentation:
  GET    /docs                   Swagger UI
  GET    /redoc                  ReDoc
```

## Database Schema

```sql
-- Companies to scrape
CREATE TABLE companies (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255),
    career_page_url VARCHAR(500) UNIQUE,
    scraper_type VARCHAR(50),      -- general, greenhouse, lever
    is_active BOOLEAN,
    last_scraped TIMESTAMP,
    created_at TIMESTAMP
);

-- Scraped job postings
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY,
    company_id INTEGER REFERENCES companies(id),
    title VARCHAR(255),
    description TEXT,
    url VARCHAR(500) UNIQUE,
    location VARCHAR(255),
    job_type VARCHAR(100),          -- Full-time, Internship
    salary_range VARCHAR(100),
    requirements TEXT,
    accepts_fresh_graduates BOOLEAN,
    min_gpa FLOAT,
    scraped_at TIMESTAMP,
    is_active BOOLEAN,
    raw_data JSON
);

-- Student profiles
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(50),
    name VARCHAR(255),
    university VARCHAR(255),
    graduation_year INTEGER,
    gpa FLOAT,
    major VARCHAR(255),
    skills JSON,                    -- ["Python", "React", ...]
    preferred_locations JSON,       -- ["SF", "NYC", "Remote"]
    preferred_job_types JSON,       -- ["Full-time", "Internship"]
    minimum_salary INTEGER,
    resume_text TEXT,
    projects JSON,
    experience TEXT,
    notification_email BOOLEAN,
    notification_whatsapp BOOLEAN,
    is_active BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- AI-generated matches
CREATE TABLE job_matches (
    id INTEGER PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    job_id INTEGER REFERENCES jobs(id),
    overall_score FLOAT,            -- 0.0 to 1.0
    skills_match_score FLOAT,
    location_match_score FLOAT,
    experience_match_score FLOAT,
    match_reasoning TEXT,           -- AI explanation
    notified BOOLEAN,
    notified_at TIMESTAMP,
    viewed BOOLEAN,
    applied BOOLEAN,
    created_at TIMESTAMP
);
```

## Data Flow

### Daily Pipeline Execution

```
08:00 AM - Trigger
    │
    ▼
┌─────────────────────┐
│  1. SCRAPING PHASE  │
│  (30-60 minutes)    │
└──────────┬──────────┘
           │
           │ For each company:
           ├─► Fetch career page
           ├─► Parse job listings
           ├─► Extract job data
           ├─► Check for duplicates
           └─► Save to database
           │
           ▼
┌─────────────────────┐
│  2. MATCHING PHASE  │
│  (15-30 minutes)    │
└──────────┬──────────┘
           │
           │ For each student:
           ├─► Get recent jobs (7 days)
           ├─► For each job:
           │   ├─► Create profile text
           │   ├─► Create job text
           │   ├─► Call GPT-4 API
           │   ├─► Parse response
           │   └─► Calculate score
           ├─► Filter: score >= 0.7
           ├─► Sort by score
           ├─► Take top 10
           └─► Save matches
           │
           ▼
┌─────────────────────┐
│ 3. NOTIFICATION     │
│    PHASE            │
│  (5-10 minutes)     │
└──────────┬──────────┘
           │
           │ For each student:
           ├─► Get unnotified matches
           ├─► Format HTML email
           ├─► Send via SendGrid
           ├─► Format WhatsApp text
           ├─► Send via Twilio
           ├─► Mark as notified
           └─► Log results
           │
           ▼
       Complete!
```

## Scalability Considerations

### Current Capacity
- **Students**: Up to 10,000
- **Companies**: Up to 1,000
- **Jobs**: Up to 100,000 active
- **Matches/day**: Up to 50,000

### Bottlenecks & Solutions

1. **Scraping Speed**
   - Current: Sequential scraping
   - Solution: Parallel scraping with thread pool
   - Code: `concurrent.futures.ThreadPoolExecutor`

2. **AI API Calls**
   - Current: Sequential GPT-4 calls
   - Solution: Batch API or async requests
   - Alternative: Fine-tuned model or embedding search

3. **Database**
   - Current: SQLite (single file)
   - Solution: PostgreSQL with connection pooling
   - Migration: Update DATABASE_URL

4. **Notification Speed**
   - Current: Sequential email sends
   - Solution: Celery task queue with Redis
   - Parallel: 10-20 emails simultaneously

### Optimization Roadmap

**Phase 1: 100 students** ✅ (Current)
- SQLite database
- Sequential processing
- Simple scheduling

**Phase 2: 1,000 students**
- PostgreSQL database
- Parallel scraping (10 threads)
- Batch notifications

**Phase 3: 10,000 students**
- Celery + Redis task queue
- Distributed workers
- Caching layer (Redis)
- CDN for static assets

**Phase 4: 100,000+ students**
- Microservices architecture
- Kubernetes deployment
- Multiple database shards
- Message queue (RabbitMQ/Kafka)
- Separate scraping cluster

## Security Considerations

### Current Implementation
- ✅ Environment variables for secrets
- ✅ .gitignore for sensitive files
- ✅ SQL injection protection (SQLAlchemy ORM)
- ✅ Input validation (Pydantic)

### Production Checklist
- [ ] Add JWT authentication
- [ ] Rate limiting on API endpoints
- [ ] HTTPS/SSL certificates
- [ ] Database encryption at rest
- [ ] API key rotation
- [ ] Audit logging
- [ ] GDPR compliance
- [ ] Data retention policies

## Monitoring & Observability

### Logging
```python
# Current: Python logging module
logger.info("Scraping completed: 50 new jobs")
logger.error(f"Failed to scrape {company.name}: {error}")

# Production: Structured logging (JSON)
{
  "timestamp": "2025-11-14T08:30:00Z",
  "level": "INFO",
  "service": "scraper",
  "company_id": 123,
  "jobs_found": 50,
  "duration_seconds": 45
}
```

### Metrics to Track
- Scraping success rate
- API response times
- Match quality scores
- Notification delivery rate
- Database query performance
- Error rates by component

### Recommended Tools
- **Logging**: Sentry, Papertrail
- **Metrics**: Prometheus + Grafana
- **APM**: New Relic, DataDog
- **Uptime**: UptimeRobot, Pingdom

## Technology Decisions

### Why FastAPI?
- Modern, fast, async-capable
- Automatic API documentation
- Type hints and validation
- Easy to learn and deploy

### Why SQLAlchemy?
- Database agnostic (SQLite → PostgreSQL)
- Powerful ORM with relationships
- Migration support (Alembic)
- Prevents SQL injection

### Why OpenAI GPT-4?
- Best-in-class language understanding
- Structured output (JSON mode)
- Handles nuanced matching
- Provides reasoning explanations

### Why SendGrid + Twilio?
- Reliable delivery
- Good free tiers
- Professional features
- Easy integration

### Why APScheduler?
- No external dependencies
- Python-native
- Flexible scheduling
- Easy to test

## Deployment Architecture

### Development
```
Local Machine
└─► SQLite database
└─► Python app (port 8000)
└─► API keys in .env
```

### Production (Single Server)
```
VPS (DigitalOcean/AWS)
├─► Nginx (reverse proxy, SSL)
│   └─► FastAPI (Gunicorn + Uvicorn)
├─► PostgreSQL (managed service)
├─► Redis (caching + Celery)
└─► Monitoring (Sentry, logs)
```

### Production (Scalable)
```
Load Balancer
├─► API Server 1 (FastAPI)
├─► API Server 2 (FastAPI)
└─► API Server 3 (FastAPI)

Worker Cluster
├─► Scraper Worker 1
├─► Scraper Worker 2
├─► Matcher Worker 1
└─► Notifier Worker 1

Data Layer
├─► PostgreSQL (primary + replica)
├─► Redis (cache + queue)
└─► S3 (resume storage)
```

---

**This architecture supports growth from 10 to 100,000+ users with strategic upgrades at each phase.**

