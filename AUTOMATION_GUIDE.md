# 🤖 AUTOMATION GUIDE - Never Run Manually Again!

## 🎯 You Already Have Auto-Scheduling!

**Good news:** Your system already runs automatically! ✅

When `api.py` is running, it automatically:
- Scrapes jobs daily at 8:00 AM
- Matches to all students
- Updates the database

**You just need to keep it running!**

---

## 🏆 Best Automation Options (Ranked)

### **Option 1: Built-In Scheduler** (Recommended - Already Works!)

**What:** Keep `api.py` running 24/7  
**Cost:** FREE  
**Difficulty:** ⭐ (Easiest)  
**Best for:** Local testing, deployed apps

#### Quick Start:

```bash
# Just run once:
python3 api.py

# Automatically runs daily at 8 AM!
```

#### Keep It Running Forever:

```bash
# Use the keep_running script:
chmod +x keep_running.sh
./keep_running.sh

# Or run in background:
nohup python3 api.py > api.log 2>&1 &
```

#### When Deployed on Railway:

```
# Runs 24/7 automatically!
# No action needed - built-in scheduler works!
```

✅ **EASIEST - Use this!**

---

### **Option 2: GitHub Actions** (Best for Automation!)

**What:** Free automation from GitHub  
**Cost:** FREE (2000 minutes/month)  
**Difficulty:** ⭐⭐ (Easy)  
**Best for:** Hands-off automation

#### Benefits:
- ✅ Runs automatically in the cloud
- ✅ No server needed
- ✅ No manual work
- ✅ Email notifications on failure
- ✅ 100% FREE

#### Setup (5 minutes):

**Step 1: Push to GitHub**

```bash
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"

# Initialize git (if not done)
git init
git add .
git commit -m "Initial commit"

# Create repo on GitHub.com, then:
git remote add origin https://github.com/YOUR_USERNAME/job-scraper.git
git push -u origin main
```

**Step 2: Add Gemini API Key to GitHub Secrets**

1. Go to your repo on GitHub
2. Click: Settings → Secrets and variables → Actions
3. Click: "New repository secret"
4. Name: `GEMINI_API_KEY`
5. Value: Your Gemini API key
6. Save

**Step 3: Enable GitHub Actions**

The workflow file is already created (`.github/workflows/daily_scrape.yml`)!

It automatically runs daily at 8 AM UTC!

✅ **Done! Fully automated!**

---

### **Option 3: Systemd Service** (Linux/Mac Background Service)

**What:** Run as system service (like WiFi, Bluetooth)  
**Cost:** FREE  
**Difficulty:** ⭐⭐⭐ (Medium)  
**Best for:** Linux servers, always-on machines

#### Setup:

**Step 1: Edit service file**

```bash
# Edit jobscraper.service
# Replace YOUR_USERNAME with your actual username
nano jobscraper.service
```

**Step 2: Install service**

```bash
# Copy to system folder
sudo cp jobscraper.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Start service
sudo systemctl start jobscraper

# Enable on boot
sudo systemctl enable jobscraper

# Check status
sudo systemctl status jobscraper
```

**Step 3: Manage service**

```bash
# View logs
sudo journalctl -u jobscraper -f

# Restart
sudo systemctl restart jobscraper

# Stop
sudo systemctl stop jobscraper
```

✅ **Runs forever, auto-restarts on crash!**

---

### **Option 4: Cron Job** (Traditional, Works Everywhere)

**What:** Schedule scraping without keeping API running  
**Cost:** FREE  
**Difficulty:** ⭐⭐ (Easy)  
**Best for:** Simple automation, no 24/7 API needed

#### Setup:

**Step 1: Create automation script**

```bash
cat > /Users/muralidharreddykakanuru/Downloads/MCP\ learn/auto_scrape.sh << 'EOF'
#!/bin/bash
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"

# Set API key
export GEMINI_API_KEY='your-key-here'

# Run scraping
python3 gemini_scraper.py --auto >> scrape.log 2>&1

# Run matching
python3 run_pipeline.py --match-only >> match.log 2>&1

echo "$(date): Scraping complete" >> automation.log
EOF

chmod +x auto_scrape.sh
```

**Step 2: Add to crontab**

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 8 AM):
0 8 * * * /Users/muralidharreddykakanuru/Downloads/MCP\ learn/auto_scrape.sh

# Save and exit (ESC, then :wq)
```

**Step 3: Verify**

```bash
# List cron jobs
crontab -l

# Check logs
tail -f automation.log
```

✅ **Runs automatically every day at 8 AM!**

---

### **Option 5: Railway Cron Jobs** (When Deployed)

**What:** Railway's built-in scheduled jobs  
**Cost:** FREE (included in free tier)  
**Difficulty:** ⭐⭐ (Easy)  
**Best for:** Deployed applications

#### Setup:

**Step 1: Deploy to Railway** (if not done)

```bash
railway up
```

**Step 2: Add Cron Job in Railway Dashboard**

1. Go to Railway dashboard
2. Select your project
3. Click "Settings"
4. Scroll to "Cron Jobs"
5. Add schedule: `0 8 * * *` (daily at 8 AM)
6. Command: `python gemini_scraper.py --auto && python run_pipeline.py --match-only`
7. Save

✅ **Runs automatically in the cloud!**

---

## 📊 Comparison

| Option | Difficulty | Server Needed | Cost | Best For |
|--------|-----------|---------------|------|----------|
| **Built-in Scheduler** | ⭐ | Yes | FREE | Deployed apps |
| **GitHub Actions** | ⭐⭐ | No | FREE | Best automation |
| **Systemd** | ⭐⭐⭐ | Yes | FREE | Linux servers |
| **Cron Job** | ⭐⭐ | No | FREE | Simple needs |
| **Railway Cron** | ⭐⭐ | Yes | FREE | Deployed apps |

---

## 🎯 Recommended Setup

### **For Local Development:**

```bash
# Use built-in scheduler
python3 api.py

# Or keep running forever:
./keep_running.sh
```

### **For Production (Deployed):**

```bash
# Deploy to Railway
railway up

# Scheduler runs automatically!
# Or add Railway cron job for backup
```

### **For Hands-Off Automation:**

```bash
# Use GitHub Actions
# Push to GitHub → Runs automatically
# Zero maintenance!
```

---

## 🔧 Modify Schedule Time

### **Built-in Scheduler (api.py):**

Edit `scheduler.py`:

```python
# Change this line:
scheduler.add_job(daily_job_scraping, 'cron', hour=8, minute=0)  # 8 AM

# To (for 10 PM):
scheduler.add_job(daily_job_scraping, 'cron', hour=22, minute=0)  # 10 PM
```

### **Cron Job:**

```bash
# Edit crontab
crontab -e

# Change schedule:
0 8 * * *    # 8 AM daily
0 22 * * *   # 10 PM daily
0 */6 * * *  # Every 6 hours
0 8 * * 1    # Every Monday at 8 AM
```

### **GitHub Actions:**

Edit `.github/workflows/daily_scrape.yml`:

```yaml
schedule:
  - cron: '0 8 * * *'   # 8 AM UTC daily
  - cron: '0 20 * * *'  # 8 PM UTC daily
```

---

## 📧 Get Notified

### **Email on Completion:**

Add to `gemini_scraper.py`:

```python
import smtplib
from email.mime.text import MIMEText

def send_notification(jobs_found):
    msg = MIMEText(f"Found {jobs_found} new jobs!")
    msg['Subject'] = 'Daily Job Scraping Complete'
    msg['From'] = 'your-email@gmail.com'
    msg['To'] = 'your-email@gmail.com'
    
    # Use your email settings
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login('your-email@gmail.com', 'your-app-password')
    server.send_message(msg)
    server.quit()
```

### **Slack/Discord Notifications:**

```python
import requests

def notify_slack(message):
    webhook_url = "your-slack-webhook-url"
    requests.post(webhook_url, json={'text': message})
```

---

## 🐛 Monitoring & Logs

### **View Logs:**

```bash
# Built-in scheduler
tail -f api.log

# Cron job
tail -f automation.log

# Systemd
sudo journalctl -u jobscraper -f

# GitHub Actions
# View in GitHub → Actions tab
```

### **Check if Running:**

```bash
# Check if API is running
ps aux | grep api.py

# Check cron jobs
crontab -l

# Check systemd service
sudo systemctl status jobscraper
```

---

## 💡 Pro Tips

### **1. Run on Multiple Schedules:**

```bash
# Cron: Run twice daily
0 8 * * * /path/to/auto_scrape.sh   # Morning
0 20 * * * /path/to/auto_scrape.sh  # Evening
```

### **2. Rotate Logs:**

```bash
# Prevent logs from growing too large
find . -name "*.log" -size +100M -delete
```

### **3. Health Check:**

```bash
# Create health check script
cat > health_check.sh << 'EOF'
#!/bin/bash
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "API is down! Restarting..."
    killall python3
    python3 api.py &
fi
EOF

# Add to cron (check every 5 minutes)
*/5 * * * * /path/to/health_check.sh
```

### **4. Backup Database:**

```bash
# Daily backup
0 2 * * * cp /path/to/jobs.db /path/to/backups/jobs-$(date +\%Y\%m\%d).db
```

---

## 🎯 Quick Start Recommendations

### **Just Starting?**

```bash
# Use built-in scheduler
python3 api.py
```

### **Want Zero Maintenance?**

```bash
# Use GitHub Actions
# Push to GitHub → Forget about it!
```

### **Deploying to Production?**

```bash
# Deploy to Railway
railway up
# Built-in scheduler works automatically!
```

### **Running on Your Own Server?**

```bash
# Use systemd
sudo systemctl enable jobscraper
```

---

## 🆘 Troubleshooting

### **Automation not running?**

```bash
# Check if scheduler is active
grep "Scheduler started" api.log

# Check cron logs (Mac)
log show --predicate 'process == "cron"' --last 1h

# Check cron logs (Linux)
grep CRON /var/log/syslog
```

### **Jobs not being found?**

```bash
# Check scraper logs
tail -f scrape.log

# Test manually
python3 gemini_scraper.py
```

### **Matches not updating?**

```bash
# Check matching logs
tail -f match.log

# Test manually
python3 run_pipeline.py --match-only
```

---

## 🎉 You're Automated!

**Choose your option:**

1. ✅ **Easiest:** Run `python3 api.py` (built-in scheduler)
2. ✅ **Best:** Use GitHub Actions (zero maintenance)
3. ✅ **Production:** Deploy to Railway (automatic)
4. ✅ **Traditional:** Use cron job

**Never run manually again!** 🚀

---

## 📋 Quick Commands

```bash
# Keep API running forever
./keep_running.sh

# Run in background
nohup python3 api.py &

# Add cron job
crontab -e

# Check if running
ps aux | grep api.py

# View logs
tail -f api.log
```

**Pick one and forget about it!** 🎯

