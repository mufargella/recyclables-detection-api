# Git Commands for Deployment

## 🚀 Push Your Code to GitHub

### Step 1: Initialize Git (if not done)
```powershell
cd "C:\Users\ASUS\Downloads\split\split\deployment"
git init
```

### Step 2: Add All Files
```powershell
git add .
```

### Step 3: Commit
```powershell
git commit -m "Initial commit - Recyclables Detection API"
```

### Step 4: Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `recyclables-detection-api`
3. Make it **PUBLIC** (for free hosting)
4. **Don't** initialize with README
5. Click "Create repository"

### Step 5: Push to GitHub
```powershell
# Replace YOUR_USERNAME with your GitHub username
git remote add origin https://github.com/YOUR_USERNAME/recyclables-detection-api.git
git branch -M main
git push -u origin main
```

---

## 📝 If You Get Errors:

### Error: "Git not found"
**Install Git**: https://git-scm.com/download/win

### Error: "Authentication failed"
**Use Personal Access Token**:
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select "repo" scope
4. Use token as password when pushing

---

## ✅ After Successful Push

Your code is now on GitHub at:
```
https://github.com/YOUR_USERNAME/recyclables-detection-api
```

Now you can deploy to Render/Railway/Hugging Face! 🚀
