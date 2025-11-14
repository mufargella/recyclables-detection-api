# ⚡ SUPER QUICK DEPLOYMENT GUIDE

## 🎯 EASIEST METHOD: RENDER (5 Minutes)

### Step 1: Push to GitHub (2 minutes)

```powershell
# In deployment folder
cd "C:\Users\ASUS\Downloads\split\split\deployment"

# Initialize git
git init

# Add files
git add .

# Commit
git commit -m "Deploy recyclables detection API"

# Create repo on GitHub first, then:
git remote add origin https://github.com/YOUR_USERNAME/recyclables-api.git
git push -u origin main
```

### Step 2: Deploy on Render (3 minutes)

1. Go to **https://render.com**
2. **Sign up** with GitHub (free)
3. Click **"New +"** → **"Web Service"**
4. **Select your repository**
5. Fill in:
   - **Name**: `recyclables-api`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Plan**: FREE
6. Click **"Create Web Service"**
7. **Wait 5-10 minutes**

### Step 3: Done! 🎉

Your API is live at:
```
https://recyclables-api.onrender.com
```

Test it:
```
https://recyclables-api.onrender.com/docs
```

---

## 📱 Update Your React App

Change API URL in your React code:

```javascript
// OLD (local):
const API_URL = 'http://localhost:8000';

// NEW (deployed):
const API_URL = 'https://recyclables-api.onrender.com';
```

---

## ⚡ ALTERNATIVE: NGROK (Instant - 30 seconds)

Want to share immediately without deployment?

1. **Download**: https://ngrok.com/download
2. **Run**:
   ```powershell
   ngrok http 8000
   ```
3. **Copy the URL** (like `https://abc123.ngrok.io`)
4. **Share it!** Anyone can access your API

---

## 🆘 HELP

**Problem: Model file too large for GitHub**

Solution: Use Git LFS or host model separately

```powershell
# Install Git LFS
git lfs install
git lfs track "*.pt"
git add .gitattributes
git commit -m "Add Git LFS"
```

**Problem: Deployment fails**

Check logs on Render dashboard and verify:
- `requirements.txt` is complete
- `app.py` exists
- Model path is correct

---

## 🎯 RECOMMENDED FOR YOU:

1. ✅ **Try Ngrok first** (30 seconds, test if it works)
2. ✅ **Then deploy to Render** (permanent, free)
3. ✅ **Update React app** with new URL

---

**Need more details? Check `DEPLOYMENT_STEPS.md`** 📖
