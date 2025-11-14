// =================================================================
// React API Integration - Complete Guide
// For Recyclable Materials Detection API
// =================================================================

// =================================================================
// 1. API Configuration
// =================================================================

// Create this file: src/config/api.js
export const API_CONFIG = {
  BASE_URL: 'http://localhost:8000',
  ENDPOINTS: {
    HEALTH: '/health',
    CLASSES: '/classes',
    PREDICT: '/predict',
    PREDICT_BASE64: '/predict/base64',
    PREDICT_BATCH: '/predict/batch',
  },
  DEFAULT_CONFIDENCE: 0.25,
};

// =================================================================
// 2. API Service Class
// =================================================================

// Create this file: src/services/apiService.js
import { API_CONFIG } from '../config/api';

class DetectionAPIService {
  constructor(baseURL = API_CONFIG.BASE_URL) {
    this.baseURL = baseURL;
  }

  // Health Check
  async checkHealth() {
    try {
      const response = await fetch(`${this.baseURL}${API_CONFIG.ENDPOINTS.HEALTH}`);
      return await response.json();
    } catch (error) {
      console.error('Health check failed:', error);
      throw error;
    }
  }

  // Get All Classes
  async getClasses() {
    try {
      const response = await fetch(`${this.baseURL}${API_CONFIG.ENDPOINTS.CLASSES}`);
      return await response.json();
    } catch (error) {
      console.error('Failed to fetch classes:', error);
      throw error;
    }
  }

  // Predict with File Upload
  async predictWithFile(file, confidence = API_CONFIG.DEFAULT_CONFIDENCE) {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(
        `${this.baseURL}${API_CONFIG.ENDPOINTS.PREDICT}?confidence=${confidence}`,
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Prediction failed:', error);
      throw error;
    }
  }

  // Predict with Base64
  async predictWithBase64(base64Image, confidence = API_CONFIG.DEFAULT_CONFIDENCE, returnImage = false) {
    try {
      const response = await fetch(`${this.baseURL}${API_CONFIG.ENDPOINTS.PREDICT_BASE64}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          image_base64: base64Image,
          confidence: confidence,
          return_image: returnImage,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Base64 prediction failed:', error);
      throw error;
    }
  }

  // Batch Predict
  async predictBatch(files, confidence = API_CONFIG.DEFAULT_CONFIDENCE) {
    try {
      const formData = new FormData();
      files.forEach((file) => {
        formData.append('files', file);
      });

      const response = await fetch(
        `${this.baseURL}${API_CONFIG.ENDPOINTS.PREDICT_BATCH}?confidence=${confidence}`,
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Batch prediction failed:', error);
      throw error;
    }
  }

  // Helper: Convert File to Base64
  fileToBase64(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.onerror = (error) => reject(error);
    });
  }
}

// Export singleton instance
export const apiService = new DetectionAPIService();

// =================================================================
// 3. React Hooks for API
// =================================================================

// Create this file: src/hooks/useDetectionAPI.js
import { useState } from 'react';
import { apiService } from '../services/apiService';

export const useDetectionAPI = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const predict = async (file, confidence = 0.25) => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiService.predictWithFile(file, confidence);
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const predictBase64 = async (base64Image, confidence = 0.25) => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiService.predictWithBase64(base64Image, confidence);
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setResult(null);
    setError(null);
  };

  return { predict, predictBase64, loading, error, result, reset };
};

// =================================================================
// 4. Example React Component - Image Upload
// =================================================================

// Create this file: src/components/ImageUploader.jsx
import React, { useState } from 'react';
import { useDetectionAPI } from '../hooks/useDetectionAPI';

const ImageUploader = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [confidence, setConfidence] = useState(0.25);
  const { predict, loading, error, result, reset } = useDetectionAPI();

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      reset();
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedFile) return;

    try {
      await predict(selectedFile, confidence);
    } catch (err) {
      console.error('Prediction error:', err);
    }
  };

  return (
    <div className="image-uploader">
      <h2>Recyclable Materials Detection</h2>

      <form onSubmit={handleSubmit}>
        <div className="upload-area">
          <input
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            disabled={loading}
          />
          
          {previewUrl && (
            <img src={previewUrl} alt="Preview" style={{ maxWidth: '300px' }} />
          )}
        </div>

        <div className="confidence-slider">
          <label>
            Confidence: {confidence}
            <input
              type="range"
              min="0.1"
              max="1.0"
              step="0.05"
              value={confidence}
              onChange={(e) => setConfidence(parseFloat(e.target.value))}
            />
          </label>
        </div>

        <button type="submit" disabled={!selectedFile || loading}>
          {loading ? 'Detecting...' : 'Detect Objects'}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="results">
          <h3>Detection Results</h3>
          <p>Found {result.num_detections} objects</p>
          
          <div className="detections">
            {result.detections.map((detection, index) => (
              <div key={index} className="detection-item">
                <strong>{detection.class_name}</strong> ({detection.material_category})
                <br />
                Confidence: {(detection.confidence * 100).toFixed(1)}%
              </div>
            ))}
          </div>

          {result.summary && (
            <div className="summary">
              <h4>Summary by Category:</h4>
              {Object.entries(result.summary.categories).map(([category, count]) => (
                <div key={category}>
                  {category}: {count}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ImageUploader;

// =================================================================
// 5. Example React Component - Camera Capture
// =================================================================

// Create this file: src/components/CameraCapture.jsx
import React, { useRef, useState } from 'react';
import { useDetectionAPI } from '../hooks/useDetectionAPI';

const CameraCapture = () => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [capturedImage, setCapturedImage] = useState(null);
  const { predictBase64, loading, error, result } = useDetectionAPI();

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setIsStreaming(true);
      }
    } catch (err) {
      console.error('Camera error:', err);
      alert('Unable to access camera');
    }
  };

  const captureImage = () => {
    const canvas = canvasRef.current;
    const video = videoRef.current;
    
    if (canvas && video) {
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0);
      
      const base64Image = canvas.toDataURL('image/jpeg').split(',')[1];
      setCapturedImage(canvas.toDataURL('image/jpeg'));
      
      // Send to API
      predictBase64(base64Image);
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const tracks = videoRef.current.srcObject.getTracks();
      tracks.forEach(track => track.stop());
      setIsStreaming(false);
    }
  };

  return (
    <div className="camera-capture">
      <h2>Camera Detection</h2>

      <div className="camera-controls">
        {!isStreaming ? (
          <button onClick={startCamera}>Start Camera</button>
        ) : (
          <>
            <button onClick={captureImage} disabled={loading}>
              Capture & Detect
            </button>
            <button onClick={stopCamera}>Stop Camera</button>
          </>
        )}
      </div>

      <video ref={videoRef} autoPlay style={{ maxWidth: '100%' }} />
      <canvas ref={canvasRef} style={{ display: 'none' }} />

      {capturedImage && <img src={capturedImage} alt="Captured" style={{ maxWidth: '300px' }} />}

      {loading && <p>Detecting...</p>}
      {error && <p className="error">Error: {error}</p>}

      {result && (
        <div className="results">
          <h3>Found {result.num_detections} objects</h3>
          {result.detections.map((det, idx) => (
            <div key={idx}>
              {det.class_name} - {(det.confidence * 100).toFixed(1)}%
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default CameraCapture;

// =================================================================
// 6. TypeScript Types (Optional)
// =================================================================

// Create this file: src/types/api.types.ts
export interface BoundingBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  width: number;
  height: number;
  area: number;
}

export interface Detection {
  detection_id: number;
  class_id: number;
  class_name: string;
  material_category: string;
  confidence: number;
  bounding_box: BoundingBox;
}

export interface ImageInfo {
  width: number;
  height: number;
  format: string;
  size_mb: number;
}

export interface Summary {
  total_objects: number;
  categories: Record<string, number>;
  classes: Record<string, number>;
  average_confidence: number;
}

export interface PredictionResponse {
  success: boolean;
  message: string;
  num_detections: number;
  detections: Detection[];
  summary: Summary;
  image_info: ImageInfo;
  inference_time_ms: number;
  timestamp: string;
}

// =================================================================
// 7. Usage in App.jsx
// =================================================================

// Update your: src/App.jsx
import React from 'react';
import ImageUploader from './components/ImageUploader';
import CameraCapture from './components/CameraCapture';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>♻️ Recyclable Materials Detection</h1>
        <p>Upload an image or use your camera to detect recyclable materials</p>
      </header>

      <main>
        <ImageUploader />
        <hr />
        <CameraCapture />
      </main>
    </div>
  );
}

export default App;

// =================================================================
// 8. CORS Configuration (if needed)
// =================================================================

// If you get CORS errors, update your Python backend config.py:
/*
CORS_ORIGINS = [
  "http://localhost:3000",  // React dev server
  "http://localhost:5173",  // Vite dev server
  "http://127.0.0.1:3000",
  "*"  // For development only!
]
*/

// =================================================================
// 9. Environment Variables
// =================================================================

// Create .env file in your React project root:
/*
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_DEFAULT_CONFIDENCE=0.25
*/

// Then use in your code:
// const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

// =================================================================
// END OF FILE
// =================================================================
