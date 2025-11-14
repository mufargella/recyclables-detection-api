# API Endpoints Reference for React Integration

## 🌐 Base URL
```
http://localhost:8000
```

---

## 📋 All Endpoints

### 1️⃣ **Health Check**
```javascript
GET /health
```

**React Example:**
```javascript
const checkHealth = async () => {
  const response = await fetch('http://localhost:8000/health');
  const data = await response.json();
  console.log(data); // { status: "healthy", model_loaded: true, ... }
};
```

---

### 2️⃣ **Get All Classes**
```javascript
GET /classes
```

**React Example:**
```javascript
const getClasses = async () => {
  const response = await fetch('http://localhost:8000/classes');
  const data = await response.json();
  console.log(data); 
  // { total_classes: 75, class_names: [...], material_categories: {...} }
};
```

---

### 3️⃣ **Predict with File Upload** ⭐ Most Used
```javascript
POST /predict?confidence=0.25&save_annotated=false
```

**React Example:**
```javascript
const predictImage = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(
    'http://localhost:8000/predict?confidence=0.25',
    {
      method: 'POST',
      body: formData,
    }
  );

  const result = await response.json();
  console.log(result);
  // {
  //   success: true,
  //   num_detections: 3,
  //   detections: [...],
  //   summary: {...}
  // }
};

// Usage in React component:
<input 
  type="file" 
  onChange={(e) => predictImage(e.target.files[0])} 
/>
```

---

### 4️⃣ **Predict with Base64**
```javascript
POST /predict/base64
```

**React Example:**
```javascript
const predictBase64 = async (base64Image) => {
  const response = await fetch('http://localhost:8000/predict/base64', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      image_base64: base64Image,
      confidence: 0.25,
      return_image: false,
    }),
  });

  const result = await response.json();
  console.log(result);
};

// Convert file to base64:
const fileToBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
};
```

---

### 5️⃣ **Batch Predict**
```javascript
POST /predict/batch?confidence=0.25
```

**React Example:**
```javascript
const predictBatch = async (files) => {
  const formData = new FormData();
  
  // Add multiple files
  Array.from(files).forEach(file => {
    formData.append('files', file);
  });

  const response = await fetch(
    'http://localhost:8000/predict/batch?confidence=0.25',
    {
      method: 'POST',
      body: formData,
    }
  );

  const result = await response.json();
  console.log(result);
  // {
  //   total_images: 3,
  //   successful: 3,
  //   results: [...]
  // }
};

// Usage:
<input 
  type="file" 
  multiple 
  onChange={(e) => predictBatch(e.target.files)} 
/>
```

---

## 📊 Response Format

### Successful Prediction Response:
```json
{
  "success": true,
  "message": "Successfully detected 3 objects",
  "num_detections": 3,
  "detections": [
    {
      "detection_id": 1,
      "class_id": 37,
      "class_name": "plastic_bottles_medium",
      "material_category": "plastic",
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
      "plastic": 2,
      "cardboard": 1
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
  "timestamp": "2025-11-14T10:30:00"
}
```

---

## 🔧 Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `confidence` | float | 0.25 | Detection confidence threshold (0.0-1.0) |
| `save_annotated` | boolean | false | Save image with bounding boxes |

---

## 🎯 Quick Copy-Paste for React

### Simple Fetch Hook:
```javascript
import { useState } from 'react';

export const useImageDetection = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const detect = async (file) => {
    setLoading(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(
        'http://localhost:8000/predict?confidence=0.25',
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) throw new Error('Detection failed');
      
      const data = await response.json();
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return { detect, loading, result, error };
};
```

### Usage in Component:
```javascript
import { useImageDetection } from './hooks/useImageDetection';

function MyComponent() {
  const { detect, loading, result, error } = useImageDetection();

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) detect(file);
  };

  return (
    <div>
      <input type="file" onChange={handleFileUpload} />
      
      {loading && <p>Detecting...</p>}
      {error && <p>Error: {error}</p>}
      
      {result && (
        <div>
          <h3>Found {result.num_detections} objects</h3>
          {result.detections.map((det, i) => (
            <div key={i}>
              {det.class_name} - {(det.confidence * 100).toFixed(1)}%
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

---

## 🚨 Error Handling

```javascript
const detectWithErrorHandling = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch('http://localhost:8000/predict', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Detection failed');
    }

    return await response.json();
  } catch (error) {
    console.error('Detection error:', error);
    alert(`Error: ${error.message}`);
    throw error;
  }
};
```

---

## 🔐 CORS Setup

If you get CORS errors, make sure your Python API allows your React app:

**In `deployment/config.py`:**
```python
CORS_ORIGINS = [
    "http://localhost:3000",  # React default
    "http://localhost:5173",  # Vite default
    "*"  # Allow all (dev only!)
]
```

---

## 🎨 Material Categories

The API returns these 6 categories:
- **cardboard** - Cardboard items
- **glass** - Glass bottles, jars, cups
- **metal** - Aluminum, iron items
- **paper** - Paper, newspapers, tissues
- **plastic** - Plastic bottles, bags, containers
- **textile** - Clothing items
- **wood** - Wooden furniture

---

## 📦 Complete Files in This Project

All React integration code is in:
```
deployment/REACT_INTEGRATION.js
```

This includes:
- ✅ API Service class
- ✅ React Hooks
- ✅ Image Uploader component
- ✅ Camera Capture component
- ✅ TypeScript types
- ✅ Full examples

---

**Copy these endpoints and use them in your React app!** 🚀
