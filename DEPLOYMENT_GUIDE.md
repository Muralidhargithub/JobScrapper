# 🚀 Deployment Guide - FREE Hosting

## 🌐 Deploy Your Job Scraper Online (FREE!)

### Option 1: Railway (Recommended - Easiest)

**Why Railway?**
- ✅ 500 hours/month FREE
- ✅ Easiest to deploy
- ✅ Automatic HTTPS
- ✅ PostgreSQL included
- ✅ Takes 5 minutes!

#### Steps:

**1. Create Account**
```
Visit: https://railway.app
Sign up with GitHub (free)
```

**2. Install Railway CLI**
```bash
# Mac (using brew)
brew install railway

# Or using npm
npm install -g @railway/cli

# Or use the website (no CLI needed)
```

**3. Deploy from Your Computer**
```bash
cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"

# Login to Railway
railway login

# Create new project
railway init

# Deploy!
railway up

# Get your URL
railway open
```

**4. Set Environment Variables (Optional)**

In Railway Dashboard:
- Go to Variables tab
- Add these if you want:
  ```
  OPENAI_API_KEY=your_key_here
  SENDGRID_API_KEY=your_key_here
  MIN_MATCH_SCORE=0.5
  ```

**5. Done! 🎉**

Your app will be live at: `https://your-app.railway.app`

Students can register at: `https://your-app.railway.app/register`

---

### Option 2: Render (Also FREE)

**Steps:**

1. **Create Account**
   - Visit: https://render.com
   - Sign up (free)

2. **Create New Web Service**
   - Click "New +"
   - Select "Web Service"
   - Connect your GitHub repo (or upload files)

3. **Configure**
   ```
   Build Command: pip install -r requirements.txt
   Start Command: python -c "from database import init_db; init_db()" && uvicorn api:app --host 0.0.0.0 --port $PORT
   ```

4. **Deploy!**
   - Click "Create Web Service"
   - Wait 5-10 minutes
   - Get your URL: `https://your-app.onrender.com`

---

### Option 3: Fly.io (FREE)

**Steps:**

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login**
   ```bash
   fly auth login
   ```

3. **Deploy**
   ```bash
   cd "/Users/muralidharreddykakanuru/Downloads/MCP learn"
   fly launch
   fly deploy
   ```

4. **Done!**
   - URL: `https://your-app.fly.dev`

---

## 🎯 After Deployment

### Your Live URLs:

**Registration Form:**
```
https://your-app.railway.app/register
```

**API Docs:**
```
https://your-app.railway.app/docs
```

**Stats:**
```
https://your-app.railway.app/stats
```

### Share with Students:

**Via Email:**
```
Subject: Register for Job Matching Platform

Hi everyone!

I built a job matching platform that uses AI to match your skills with job opportunities.

Register here: https://your-app.railway.app/register

It only takes 2 minutes!
```

**Via WhatsApp/Text:**
```
📢 Register for personalized job matches:
https://your-app.railway.app/register
```

**Via QR Code:**
- Use https://qr-code-generator.com
- Input your URL
- Print and share!

---

## 🔧 Managing Your Deployment

### Railway Dashboard:

**View Logs:**
```bash
railway logs
```

**Check Status:**
```bash
railway status
```

**Update Deployment:**
```bash
# Make changes to your code
railway up
```

### Add Custom Domain (Optional):

In Railway Dashboard:
1. Go to Settings
2. Click "Domains"
3. Add: `jobs.yourdomain.com`
4. Update DNS as instructed

---

## 💰 Cost Breakdown

### Railway FREE Tier:
- ✅ 500 hours/month (plenty!)
- ✅ 512MB RAM
- ✅ Automatic HTTPS
- ✅ PostgreSQL database
- **Cost: $0/month**

### When You Grow:
- **Hobby Plan**: $5/month (unlimited hours)
- **Pro Plan**: $20/month (more resources)

### For 100 Students:
- FREE tier is enough!
- System uses minimal resources
- Can handle 1000+ students on FREE tier

---

## 🎯 What Students See

**Registration Page:**
```
https://your-app.railway.app/register

Beautiful purple gradient form
↓
Fill skills, location, preferences
↓
Submit
↓
Success! 🎉
```

**Check Matches:**
```
https://your-app.railway.app/students/email/their-email@university.edu
```

**API Access:**
```
https://your-app.railway.app/docs
```

---

## 🔒 Security for Production

**Add these before sharing widely:**

1. **Environment Variables** (don't commit secrets)
2. **Rate Limiting** (prevent abuse)
3. **Authentication** (for admin endpoints)
4. **Database Backups** (Railway does this automatically)

---

## 🐛 Troubleshooting

### Deployment Failed?
```bash
# Check logs
railway logs

# Common issues:
# - Missing environment variables
# - Database connection
# - Port binding
```

### App Sleeping?
- Render free tier: Apps sleep after 15 min inactivity
- Railway free tier: No sleeping!
- First request might be slow (cold start)

### Database Issues?
```bash
# Railway includes PostgreSQL
# Access in dashboard under "Database" tab
```

---

## 📊 Monitor Your App

**Railway Dashboard Shows:**
- ✅ Active users
- ✅ API calls
- ✅ Memory usage
- ✅ CPU usage
- ✅ Deployment history
- ✅ Logs

**Set Up Alerts:**
- Get notified if app goes down
- Monitor resource usage
- Track errors

---

## 🎉 You're Live!

**Your app is now accessible 24/7 from anywhere!**

**Share these links:**
- Registration: `https://your-app.railway.app/register`
- API: `https://your-app.railway.app/docs`
- Stats: `https://your-app.railway.app/stats`

**Students can register from:**
- Their phones 📱
- Laptops 💻
- Anywhere in the world 🌍

---

**Questions? Check Railway docs: https://docs.railway.app**

