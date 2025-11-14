# 🚀 QUICK START GUIDE

## Get Your API Running in 3 Minutes!

### Step 1: Navigate to Deployment Folder
```cmd
cd deployment
```

### Step 2: Run the Startup Script

**Windows:**
```cmd
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

The script will:
- ✅ Create a virtual environment
- ✅ Install all dependencies
- ✅ Start the API server

### Step 3: Test the API

Open your browser and visit:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Step 4: Make Your First Prediction

**Option A: Use the Interactive Docs**
1. Go to http://localhost:8000/docs
2. Click on "POST /predict"
3. Click "Try it out"
4. Upload an image
5. Click "Execute"

**Option B: Use cURL**
```bash
curl -X POST "http://localhost:8000/predict?confidence=0.25" \
  -F "file=@path/to/your/image.jpg"
```

**Option C: Use Python**
```python
import requests

with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/predict',
        files={'file': f},
        params={'confidence': 0.25}
    )
print(response.json())
```

### Step 5: Run the Test Suite

```cmd
cd tests
python test_api.py
```

---

## 📋 Expected Response Format

```json
{
  "success": true,
  "num_detections": 3,
  "detections": [
    {
      "class_name": "plastic_bottles_medium",
      "material_category": "plastic",
      "confidence": 0.8945,
      "bounding_box": {
        "x1": 123.45,
        "y1": 67.89,
        "x2": 456.78,
        "y2": 234.56
      }
    }
  ],
  "summary": {
    "total_objects": 3,
    "categories": {
      "plastic": 2,
      "cardboard": 1
    }
  }
}
```

---

## 🛠️ Troubleshooting

**Problem: "Module not found"**
```bash
# Make sure virtual environment is activated
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Then install requirements
pip install -r requirements.txt
```

**Problem: "Port 8000 already in use"**
- Close other applications using port 8000
- Or change the port in `config.py` (set API_PORT=8001)

**Problem: "Model file not found"**
- Check that your model exists at: `../yolov8_custom/train/weights/best.pt`
- Update MODEL_PATH in `config.py` if your model is elsewhere

---

## 📖 Next Steps

1. **Read the full README**: `README.md`
2. **Explore API endpoints**: http://localhost:8000/docs
3. **Test with your images**: Upload your own images via the API
4. **Deploy to production**: See README for deployment options

---

## 🎯 Key Features

- ✅ 75 recyclable material classes
- ✅ 6 material categories (cardboard, glass, metal, paper, plastic, textile, wood)
- ✅ REST API with FastAPI
- ✅ File upload or Base64 input
- ✅ Batch processing
- ✅ Interactive documentation
- ✅ Production-ready with Docker

---

## 💡 Quick Tips

1. **Adjust confidence**: Lower values (0.1-0.3) detect more objects but may have false positives
2. **Use batch endpoint**: More efficient for multiple images
3. **Check logs**: All errors are logged with details
4. **Test thoroughly**: Use the test suite before deployment

---

## 📞 Need Help?

- **Documentation**: http://localhost:8000/docs
- **Check README**: Full documentation in `README.md`
- **Review logs**: Check console output for errors

---

**Happy Detecting! 🌍♻️**
