# 🚀 EASY SETUP GUIDE

**Complete setup in 10 minutes!**

---

## 📋 What You're Building

A smart job matching system that:
- Students register their skills
- AI finds relevant jobs automatically
- Matches jobs to each student
- 100% FREE to run!

---

## ⚡ Quick Setup (Copy-Paste Commands)

### **Step 1: Install Everything** (2 minutes)

Open terminal and run:

```bash
# Go to project folder
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"

# Install Python packages
pip3 install -r requirements.txt

# Setup database
python3 -c "from database import init_db; init_db()"

# Add companies to database
python3 init_companies.py
```

**Wait for it to finish...** ⏳

---

### **Step 2: Get FREE AI Key** (30 seconds)

1. **Open browser:** https://makersuite.google.com/app/apikey
2. **Click:** "Get API Key"
3. **Click:** "Create API key in new project"
4. **Copy** the key (looks like: `AIzaSy...`)

**Then in terminal:**

```bash
# Paste your key here
export GEMINI_API_KEY='AIzaSy...'

# Make it permanent (optional)
echo 'export GEMINI_API_KEY="AIzaSy..."' >> ~/.zshrc
```

---

### **Step 3: Start the System** (10 seconds)

```bash
# Start the server
python3 api.py
```

**Keep this terminal open!** The server must stay running.

You'll see:
```
INFO: Uvicorn running on http://0.0.0.0:8000
```

✅ **System is now running!**

---

## 👥 Student Registration

### **Open in browser:**

```
http://localhost:8000/register
```

**Students fill out:**
- Name, Email, University
- Skills (type and press Enter for each)
- Preferred locations (click to select)
- Submit!

---

## 🤖 Run Job Scraping

**Open a NEW terminal** (keep the first one running!)

```bash
# Go to project folder
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"

# Run AI job scraper
python3 gemini_scraper.py
```

**What happens:**
1. AI analyzes all student skills
2. Determines what jobs to search
3. Scrapes LinkedIn for relevant jobs
4. Asks: "Continue with scraping? (y/n)"
5. Type: `y`
6. Finds 80-150 jobs!
7. Asks: "Save to database? (y/n)"
8. Type: `y`

✅ **Jobs saved!**

---

## 🎯 Match Jobs to Students

**In the same terminal:**

```bash
python3 run_pipeline.py --match-only
```

**What happens:**
1. Reads all students
2. Reads all jobs
3. Matches each student with relevant jobs
4. Saves matches to database

✅ **Matching complete!**

---

## 📊 Check Results

### **In browser:**

**View all students:**
```
http://localhost:8000/students/
```

**View student matches:**
```
http://localhost:8000/students/1/matches
```

**View statistics:**
```
http://localhost:8000/stats
```

### **Or in terminal:**

```bash
# View student 1's matches
curl http://localhost:8000/students/1/matches

# View all students
curl http://localhost:8000/students/

# View statistics
curl http://localhost:8000/stats
```

---

## 📁 Folder Structure

```
MCP learn/
├── api.py                    ← Main server
├── gemini_scraper.py         ← AI job scraper
├── run_pipeline.py           ← Matching engine
├── database.py               ← Database setup
├── requirements.txt          ← Dependencies
├── static/
│   └── register.html         ← Registration form
└── scrapers/
    └── ...                   ← Scraping code
```

---

## 🔄 Daily Workflow

### **Every Day (or Weekly):**

**Terminal 1:**
```bash
# Start server (if not running)
python3 api.py
```

**Terminal 2:**
```bash
# Scrape new jobs
python3 gemini_scraper.py

# Match to students
python3 run_pipeline.py --match-only
```

**That's it!** Students get updated matches! ✅

---

## 🌐 Deploy Online (Optional)

### **Make it accessible from anywhere:**

```bash
# Install Railway CLI
brew install railway

# Login to Railway
railway login

# Create project
railway init

# Deploy!
railway up

# Get your URL
railway open
```

**Your app is now live!** 🎉

**Share with students:**
```
https://your-app.railway.app/register
```

---

## 🆘 Troubleshooting

### **Error: "ModuleNotFoundError"**
```bash
# Install packages again
pip3 install -r requirements.txt
```

### **Error: "Address already in use"**
```bash
# Kill existing process
lsof -ti:8000 | xargs kill -9

# Start again
python3 api.py
```

### **Error: "No module named 'playwright'"**
```bash
# Install playwright
pip3 install playwright
playwright install firefox
```

### **Can't access http://localhost:8000**
- Make sure `python3 api.py` is still running
- Check for error messages in that terminal
- Try: http://127.0.0.1:8000 instead

### **No jobs found when scraping**
- LinkedIn might be rate-limiting
- Try again in 5 minutes
- Or use test jobs: `python3 add_test_jobs.py`

### **Gemini API error**
- Check your API key is correct
- Verify at: https://makersuite.google.com/app/apikey
- Re-export: `export GEMINI_API_KEY='your-key'`

---

## 💡 Quick Commands Reference

### **Server Commands**
```bash
python3 api.py                          # Start server
```

### **Job Scraping**
```bash
python3 gemini_scraper.py               # AI scraper (best)
python3 smart_scraper.py                # Rule-based (no AI key needed)
python3 add_test_jobs.py                # Add test jobs (for testing)
```

### **Matching**
```bash
python3 run_pipeline.py --match-only    # Match jobs to students
python3 run_pipeline.py                 # Full pipeline (scrape + match)
```

### **Testing**
```bash
curl http://localhost:8000/students/    # List all students
curl http://localhost:8000/stats        # View statistics
curl http://localhost:8000/students/1/matches  # View matches
```

### **Deployment**
```bash
railway login                           # Login to Railway
railway up                              # Deploy
railway open                            # Open in browser
railway logs                            # View logs
```

---

## 📊 System Overview

```
┌─────────────┐
│  Students   │ → Register at /register
└─────────────┘
       ↓
┌─────────────┐
│  Database   │ ← Stores student info
└─────────────┘
       ↓
┌─────────────┐
│ AI Scraper  │ ← Finds relevant jobs (Gemini AI)
└─────────────┘
       ↓
┌─────────────┐
│  Matching   │ ← Matches jobs to students
└─────────────┘
       ↓
┌─────────────┐
│   Results   │ → Students view their matches
└─────────────┘
```

---

## 🎯 What Each File Does

| File | What It Does |
|------|--------------|
| **api.py** | Main server - handles all requests |
| **gemini_scraper.py** | Uses AI to find jobs based on student skills |
| **smart_scraper.py** | Non-AI scraper (backup option) |
| **run_pipeline.py** | Matches jobs to students |
| **database.py** | Database models and setup |
| **config.py** | Configuration settings |
| **init_companies.py** | Adds company list to database |
| **add_test_jobs.py** | Adds sample jobs for testing |

---

## ✅ Checklist

**Setup:**
- [ ] Install dependencies (`pip3 install -r requirements.txt`)
- [ ] Initialize database (`python3 -c "from database import init_db; init_db()"`)
- [ ] Add companies (`python3 init_companies.py`)
- [ ] Get Gemini API key (https://makersuite.google.com/app/apikey)
- [ ] Set API key (`export GEMINI_API_KEY='...'`)
- [ ] Start server (`python3 api.py`)

**Testing:**
- [ ] Register a test student (http://localhost:8000/register)
- [ ] Run scraper (`python3 gemini_scraper.py`)
- [ ] Run matching (`python3 run_pipeline.py --match-only`)
- [ ] Check matches (http://localhost:8000/students/1/matches)

**Deploy (Optional):**
- [ ] Install Railway (`brew install railway`)
- [ ] Deploy (`railway up`)
- [ ] Share URL with students

---

## 🎉 You're Done!

**Your system is ready!**

**Students can:**
- Register at: http://localhost:8000/register
- View matches anytime
- Get personalized job recommendations

**You can:**
- Run scraper daily/weekly
- Track statistics
- Deploy online for 24/7 access

---

## 📚 Need More Help?

**Documentation Files:**
- **README.md** - Project overview
- **QUICKSTART.md** - Detailed guide
- **DEPLOYMENT_GUIDE.md** - Deploy to cloud
- **FREE_AI_OPTIONS.md** - AI options comparison
- **SCRAPING_GUIDE.md** - Scraping strategies

**Commands:**
```bash
# View file
cat README.md

# Or open in browser after deploying
http://localhost:8000/docs
```

---

## 💰 Costs

| Service | Cost |
|---------|------|
| Python | FREE |
| Database (SQLite) | FREE |
| Gemini AI | FREE (1500/day) |
| LinkedIn Scraping | FREE |
| Local Running | FREE |
| Railway Deploy | FREE (500hrs/month) |
| **TOTAL** | **$0** |

**Everything is FREE!** 🎉

---

## 🚀 Quick Start Copy-Paste

**Complete setup in one go:**

```bash
# Setup
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"
pip3 install -r requirements.txt
python3 -c "from database import init_db; init_db()"
python3 init_companies.py

# Get Gemini key from: https://makersuite.google.com/app/apikey
export GEMINI_API_KEY='your-key-here'

# Start server (Terminal 1)
python3 api.py

# In new Terminal 2:
python3 gemini_scraper.py
python3 run_pipeline.py --match-only

# Open browser:
open http://localhost:8000/register
```

**Done!** ✅

---

## 🎯 Next Steps

1. ✅ Complete setup above
2. ✅ Register 2-3 test students
3. ✅ Run scraper and matching
4. ✅ Verify matches work
5. ✅ Share with real students!
6. ✅ Deploy online (optional)
7. ✅ Set up daily automation

**You're ready to help students find jobs!** 🎉

---

**Questions? Check the other documentation files or run with test data first!**

