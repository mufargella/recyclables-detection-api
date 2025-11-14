# 🚀 DEPLOYMENT GUIDE - Step by Step

## Choose Your Platform (Pick One):

1. **Render** - Easiest, 100% Free forever ⭐ RECOMMENDED
2. **Hugging Face** - Great for ML, Free
3. **Railway** - Fast setup, Free trial

---

# 🎯 OPTION 1: RENDER (RECOMMENDED)

## ✅ Why Render?
- ✅ 100% Free forever
- ✅ No credit card needed
- ✅ Automatic HTTPS
- ✅ Easy setup (5 minutes)
- ✅ Automatic deploys from GitHub

---

## 📋 Step-by-Step: Deploy to Render

### **STEP 1: Prepare Your Code**

1. Create a new file in `deployment` folder called `render.yaml`:

```yaml
services:
  - type: web
    name: recyclables-detection-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.10.0
```

2. Make sure you have these files:
   - ✅ `requirements.txt`
   - ✅ `app.py`
   - ✅ `config.py`
   - ✅ `model_loader.py`

---

### **STEP 2: Create GitHub Repository**

1. Go to https://github.com/new
2. Create a new repository (e.g., `recyclables-detection-api`)
3. **Make it PUBLIC** (important for free tier)

4. Push your code to GitHub:

```powershell
# In your deployment folder
cd "C:\Users\ASUS\Downloads\split\split\deployment"

# Initialize git (if not already)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Recyclables Detection API"

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/recyclables-detection-api.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

### **STEP 3: Deploy on Render**

1. **Go to**: https://render.com
2. **Sign up** with GitHub (free account)
3. Click **"New +"** → **"Web Service"**
4. **Connect your GitHub repository**
5. Configure:
   - **Name**: `recyclables-detection-api`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Select **Free**

6. Click **"Create Web Service"**

7. **Wait 5-10 minutes** for deployment

8. **You'll get a URL like**:
   ```
   https://recyclables-detection-api.onrender.com
   ```

9. **Test your API**:
   - Visit: `https://YOUR-APP.onrender.com/docs`
   - Try: `https://YOUR-APP.onrender.com/health`

---

### **STEP 4: Update React App**

In your React app, change the API URL:

```javascript
// Before (local):
const API_URL = 'http://localhost:8000';

// After (deployed):
const API_URL = 'https://YOUR-APP.onrender.com';
```

---

## ⚠️ IMPORTANT: Model File

Your model file (`best.pt`) is large. You have 2 options:

### **Option A: Upload model to cloud storage**
1. Upload `best.pt` to Google Drive or Dropbox
2. Get a direct download link
3. Update `model_loader.py` to download it on startup

### **Option B: Include in repo (if < 100MB)**
1. Make sure model is in `yolov8_custom/train/weights/best.pt`
2. Git will upload it with your code

---

## 🎉 Done! Your API is Live!

Access your deployed API:
- **API Docs**: `https://YOUR-APP.onrender.com/docs`
- **Health Check**: `https://YOUR-APP.onrender.com/health`
- **Predict**: `https://YOUR-APP.onrender.com/predict`

---

# 🎯 OPTION 2: HUGGING FACE SPACES

## ✅ Why Hugging Face?
- ✅ Free forever
- ✅ Great for ML models
- ✅ Easy to share
- ✅ Built-in UI

---

## 📋 Step-by-Step: Deploy to Hugging Face

### **STEP 1: Create Account**
1. Go to https://huggingface.co/
2. Sign up for free

---

### **STEP 2: Create a Space**
1. Click **"Spaces"** → **"Create new Space"**
2. Choose:
   - **Name**: `recyclables-detection`
   - **License**: `MIT`
   - **SDK**: `Docker`
3. Click **"Create Space"**

---

### **STEP 3: Upload Files**

1. Click **"Files"** → **"Add file"**
2. Upload these files:
   - `app.py`
   - `config.py`
   - `model_loader.py`
   - `requirements.txt`
   - `Dockerfile`
   - `utils/` folder

3. Or use Git:
```powershell
git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/recyclables-detection
git push hf main
```

---

### **STEP 4: Wait for Build**

Your Space will build automatically (10-15 minutes)

---

### **STEP 5: Access Your API**

Your API will be at:
```
https://YOUR_USERNAME-recyclables-detection.hf.space
```

Test it:
```
https://YOUR_USERNAME-recyclables-detection.hf.space/docs
```

---

# 🎯 OPTION 3: RAILWAY (FASTEST)

## ✅ Why Railway?
- ✅ Super fast deployment (2 minutes)
- ✅ Free trial $5 credit
- ✅ Auto-deploy from GitHub

---

## 📋 Step-by-Step: Deploy to Railway

### **STEP 1: Prepare Code**

Make sure you have `requirements.txt` and `app.py`

---

### **STEP 2: Deploy**

1. Go to https://railway.app/
2. Sign up with GitHub
3. Click **"New Project"**
4. Select **"Deploy from GitHub repo"**
5. Choose your repository
6. Railway will auto-detect Python
7. Click **"Deploy"**

---

### **STEP 3: Configure**

1. Go to **"Variables"** tab
2. Add:
   ```
   PORT=8000
   ```

3. Go to **"Settings"** → **"Networking"**
4. Click **"Generate Domain"**

---

### **STEP 4: Access**

Your API URL:
```
https://your-app.railway.app
```

Test:
```
https://your-app.railway.app/docs
```

---

# 🚨 TROUBLESHOOTING

## Problem: "Model file not found"

**Solution**: Update `config.py`:

```python
# Instead of local path
MODEL_PATH = os.getenv(
    "MODEL_PATH", 
    "https://your-cloud-storage.com/best.pt"  # Use cloud URL
)
```

---

## Problem: "Out of memory"

**Solution**: Use a smaller model or upgrade to paid plan

---

## Problem: "Build failed"

**Solution**: Check `requirements.txt` has all dependencies:
```txt
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
python-multipart>=0.0.6
pydantic>=2.0.0
ultralytics>=8.0.0
opencv-python>=4.8.0
numpy>=1.24.0
Pillow>=10.0.0
```

---

# ✅ CHECKLIST BEFORE DEPLOYING

Before you deploy, make sure:

- [ ] All files are in `deployment` folder
- [ ] `requirements.txt` is complete
- [ ] Model file location is configured
- [ ] CORS is configured for your React app
- [ ] You tested locally and it works
- [ ] GitHub repository is created (for Render/Railway)

---

# 🎉 AFTER DEPLOYMENT

## Update Your React App:

```javascript
// src/config/api.js
export const API_CONFIG = {
  // Change this to your deployed URL
  BASE_URL: 'https://your-app.onrender.com',  // Or Railway/HF URL
  ENDPOINTS: {
    HEALTH: '/health',
    CLASSES: '/classes',
    PREDICT: '/predict',
    PREDICT_BASE64: '/predict/base64',
    PREDICT_BATCH: '/predict/batch',
  },
};
```

---

# 📊 COMPARISON

| Platform | Setup Time | Cost | Difficulty |
|----------|------------|------|------------|
| **Render** | 10 min | FREE | ⭐⭐ Easy |
| **Hugging Face** | 15 min | FREE | ⭐⭐⭐ Medium |
| **Railway** | 5 min | $5 trial | ⭐ Very Easy |

---

# 🎯 MY RECOMMENDATION:

## For You:
1. **Start with Render** (free forever, easy)
2. If Render doesn't work, try **Railway** (fastest)
3. For ML showcase, use **Hugging Face**

---

# 📞 NEED HELP?

If deployment fails:
1. Check the logs in your platform dashboard
2. Make sure `requirements.txt` is correct
3. Verify model file path is correct
4. Check if PORT environment variable is set

---

**Ready to deploy? Follow the steps for Render (easiest) above!** 🚀
