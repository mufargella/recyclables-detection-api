# 🌍 Recyclable Materials Detection API

A production-ready REST API for detecting and classifying recyclable materials using YOLOv8 object detection. This API can identify 75 different types of recyclable items across 6 material categories: cardboard, glass, metal, paper, plastic, textile, and wood.

---

## 📋 Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Example Requests](#example-requests)
- [Deployment](#deployment)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

- 🎯 **75 Class Detection**: Detects 75 different types of recyclable materials
- 📦 **6 Material Categories**: Cardboard, Glass, Metal, Paper, Plastic, Textile, Wood
- 🚀 **Fast Inference**: Optimized YOLOv8 model for real-time detection
- 🔌 **REST API**: Easy-to-use REST endpoints with FastAPI
- 📸 **Multiple Input Formats**: File upload or Base64 encoded images
- 🔄 **Batch Processing**: Process multiple images in a single request
- 📊 **Detailed Results**: Bounding boxes, confidence scores, material categories
- 🐳 **Docker Support**: Containerized deployment ready
- 📖 **Interactive Docs**: Automatic API documentation (Swagger/ReDoc)
- ✅ **Production Ready**: Error handling, logging, validation

---

## 🚀 Quick Start

### Windows

```cmd
cd deployment
start.bat
```

### Linux/Mac

```bash
cd deployment
chmod +x start.sh
./start.sh
```

The API will be available at: **http://localhost:8000**

Interactive documentation: **http://localhost:8000/docs**

---

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Virtual environment (recommended)

### Step 1: Clone and Navigate

```bash
cd deployment
```

### Step 2: Create Virtual Environment

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `ultralytics` - YOLOv8 framework
- `opencv-python` - Image processing
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `torch` - PyTorch (deep learning)
- And other required packages

### Step 4: Verify Model Path

Ensure your trained model is available at:
```
../yolov8_custom/train/weights/best.pt
```

Or update `MODEL_PATH` in `config.py` or `.env` file.

---

## 🎮 Usage

### Starting the Server

**Option 1: Using Python directly**
```bash
python app.py
```

**Option 2: Using Uvicorn**
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

**Option 3: Using Docker**
```bash
docker-compose up --build
```

### Testing the API

Once the server is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

Run the test script:
```bash
cd tests
python test_api.py
```

---

## 🔌 API Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is running and the model is loaded.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2025-11-09T10:30:00",
  "version": "1.0.0"
}
```

---

### 2. Get Classes
**GET** `/classes`

Get all available detection classes and material categories.

**Response:**
```json
{
  "total_classes": 75,
  "class_names": ["cardboard_bags", "glass_bottle_medium", ...],
  "material_categories": {
    "cardboard": [...],
    "glass": [...],
    ...
  }
}
```

---

### 3. Predict (File Upload)
**POST** `/predict`

Upload an image file for detection.

**Parameters:**
- `file` (required): Image file (JPG, PNG, etc.)
- `confidence` (optional): Confidence threshold (0.0-1.0, default: 0.25)
- `save_annotated` (optional): Save annotated image (default: false)

**Response:**
```json
{
  "success": true,
  "message": "Successfully detected 3 objects",
  "num_detections": 3,
  "detections": [
    {
      "detection_id": 1,
      "class_id": 1,
      "class_name": "cardboard_boxes",
      "material_category": "cardboard",
      "confidence": 0.8945,
      "bounding_box": {
        "x1": 123.45,
        "y1": 67.89,
        "x2": 456.78,
        "y2": 234.56,
        "width": 333.33,
        "height": 166.67,
        "area": 55555.56
      }
    }
  ],
  "summary": {
    "total_objects": 3,
    "categories": {
      "cardboard": 2,
      "plastic": 1
    },
    "average_confidence": 0.8523
  },
  "image_info": {
    "width": 1920,
    "height": 1080,
    "format": "JPG",
    "size_mb": 2.5
  },
  "inference_time_ms": 45.6,
  "timestamp": "2025-11-09T10:30:00"
}
```

---

### 4. Predict (Base64)
**POST** `/predict/base64`

Send a Base64 encoded image for detection.

**Request Body:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAA...",
  "confidence": 0.25,
  "return_image": false
}
```

**Response:** Same format as file upload endpoint.

---

### 5. Batch Predict
**POST** `/predict/batch`

Process multiple images at once (max 20 images).

**Parameters:**
- `files` (required): Multiple image files
- `confidence` (optional): Confidence threshold (0.0-1.0)

**Response:**
```json
{
  "success": true,
  "total_images": 3,
  "successful": 3,
  "failed": 0,
  "total_detections": 8,
  "results": [...],
  "timestamp": "2025-11-09T10:30:00"
}
```

---

## 💡 Example Requests

### Using cURL

**1. Health Check:**
```bash
curl -X GET "http://localhost:8000/health"
```

**2. File Upload:**
```bash
curl -X POST "http://localhost:8000/predict?confidence=0.25" \
  -F "file=@/path/to/image.jpg"
```

**3. Base64 Prediction:**
```bash
curl -X POST "http://localhost:8000/predict/base64" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "BASE64_STRING_HERE",
    "confidence": 0.25
  }'
```

**4. Batch Prediction:**
```bash
curl -X POST "http://localhost:8000/predict/batch?confidence=0.25" \
  -F "files=@image1.jpg" \
  -F "files=@image2.jpg"
```

### Using Python

```python
import requests

# File upload
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:8000/predict',
        files=files,
        params={'confidence': 0.25}
    )
    print(response.json())

# Base64
import base64
with open('image.jpg', 'rb') as f:
    image_base64 = base64.b64encode(f.read()).decode('utf-8')

response = requests.post(
    'http://localhost:8000/predict/base64',
    json={
        'image_base64': image_base64,
        'confidence': 0.25
    }
)
print(response.json())
```

### Using JavaScript

```javascript
// File upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/predict?confidence=0.25', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// Base64
const base64Image = 'data:image/jpeg;base64,/9j/4AAQSkZJRg...';

fetch('http://localhost:8000/predict/base64', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    image_base64: base64Image,
    confidence: 0.25
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## 🚢 Deployment

### Option 1: Render (Recommended)

1. Create a `render.yaml` file:
```yaml
services:
  - type: web
    name: recyclables-detection-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app:app --host 0.0.0.0 --port $PORT
```

2. Connect your repository to Render
3. Deploy automatically

**Render Free Tier**: Perfect for testing and small-scale use.

### Option 2: Hugging Face Spaces

1. Create a new Space
2. Upload your code
3. Add your model to the repository
4. Set up the environment variables

### Option 3: Railway

1. Connect your GitHub repository
2. Railway auto-detects Python
3. Add environment variables
4. Deploy with one click

### Option 4: Docker

**Build and run:**
```bash
docker build -t recyclables-api .
docker run -p 8000:8000 recyclables-api
```

**Or use Docker Compose:**
```bash
docker-compose up --build
```

### Option 5: AWS/GCP/Azure

Deploy using your preferred cloud platform's container service:
- AWS: Elastic Beanstalk or ECS
- GCP: Cloud Run or App Engine
- Azure: App Service or Container Instances

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```env
# Model Configuration
MODEL_PATH=../yolov8_custom/train/weights/best.pt
DATA_YAML_PATH=../splitted/data.yaml

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Model Inference Settings
CONFIDENCE_THRESHOLD=0.25
IOU_THRESHOLD=0.45
MAX_DETECTIONS=100
IMAGE_SIZE=640

# File Upload Settings
MAX_IMAGE_SIZE=10485760  # 10MB

# CORS Settings
CORS_ORIGINS=*

# Logging
LOG_LEVEL=INFO
```

### Adjusting Confidence Threshold

- **Lower (0.1-0.3)**: More detections, but may include false positives
- **Medium (0.3-0.5)**: Balanced approach (default: 0.25)
- **Higher (0.5-0.9)**: Fewer detections, higher precision

---

## 📁 Project Structure

```
deployment/
├── app.py                  # Main FastAPI application
├── config.py              # Configuration settings
├── model_loader.py        # Model loading and inference
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules
├── start.bat            # Windows startup script
├── start.sh             # Linux/Mac startup script
├── README.md            # This file
├── utils/
│   ├── __init__.py
│   └── image_utils.py   # Image processing utilities
├── tests/
│   └── test_api.py      # API testing script
├── uploads/             # Temporary uploaded images
└── results/             # Annotated result images
```

---

## 🐛 Troubleshooting

### Common Issues

**1. Model file not found**
```
Error: Could not load model. Tried paths: ...
```
**Solution:** Update `MODEL_PATH` in `config.py` to point to your model file.

**2. Port already in use**
```
Error: [Errno 10048] error while attempting to bind on address
```
**Solution:** Change `API_PORT` in config or stop the other process using port 8000.

**3. CUDA/GPU errors**
```
AssertionError: Torch not compiled with CUDA enabled
```
**Solution:** The API works fine on CPU. For GPU, install CUDA-enabled PyTorch:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

**4. Import errors**
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solution:** Ensure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements.txt
```

**5. Image upload fails**
```
Error: File size exceeds maximum allowed size
```
**Solution:** Adjust `MAX_IMAGE_SIZE` in config.py or compress your image.

### Checking Logs

Logs are printed to console. Adjust verbosity with `LOG_LEVEL`:
- `DEBUG`: Detailed information
- `INFO`: General information (default)
- `WARNING`: Warning messages only
- `ERROR`: Error messages only

---

## 📊 Performance Tips

1. **Use GPU if available**: Install CUDA-enabled PyTorch for faster inference
2. **Adjust image size**: Lower `IMAGE_SIZE` (e.g., 416) for faster but less accurate results
3. **Increase confidence threshold**: Higher threshold = fewer detections = faster processing
4. **Use batch endpoint**: More efficient for multiple images

---

## 🔒 Security Considerations

- Set proper `CORS_ORIGINS` in production (not `*`)
- Add authentication/API keys for production use
- Limit file upload sizes (`MAX_IMAGE_SIZE`)
- Run behind a reverse proxy (nginx, Caddy)
- Use HTTPS in production
- Implement rate limiting for public APIs

---

## 📝 License

This project is for educational and research purposes. Please ensure compliance with YOLOv8's license when deploying.

---

## 🤝 Support

For issues, questions, or contributions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review API documentation at `/docs`
3. Check logs for detailed error messages

---

## 🎉 Success!

Your Recyclable Materials Detection API is now ready for deployment! 🚀

Visit http://localhost:8000/docs to start testing the API.

---

**Built with ❤️ using YOLOv8, FastAPI, and OpenCV**
