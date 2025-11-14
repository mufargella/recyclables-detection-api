# 🏗️ System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  (Web Browser, Mobile App, Python Script, cURL, Postman)       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/JSON
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API LAYER (FastAPI)                         │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Endpoints:                                                │  │
│  │  • GET  /health          - Health check                   │  │
│  │  • GET  /classes         - Get detection classes          │  │
│  │  • POST /predict         - File upload prediction         │  │
│  │  • POST /predict/base64  - Base64 prediction              │  │
│  │  • POST /predict/batch   - Batch processing               │  │
│  │  • GET  /docs            - API documentation              │  │
│  └───────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                          │
│  ┌──────────────────┐  ┌────────────────┐  ┌─────────────────┐ │
│  │  Model Loader    │  │ Image Utils    │  │  Config Manager │ │
│  │  (Singleton)     │  │ (Validation)   │  │  (Settings)     │ │
│  └──────────────────┘  └────────────────┘  └─────────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MODEL LAYER                                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │            YOLOv8 Object Detection Model                   │  │
│  │              (best.pt - 75 classes)                        │  │
│  │                                                            │  │
│  │  Categories: Cardboard, Glass, Metal, Paper,              │  │
│  │              Plastic, Textile, Wood                        │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Request Flow

### 1. File Upload Prediction Flow

```
Client                 API                Utils              Model
  |                     |                   |                   |
  |--POST /predict----->|                   |                   |
  |  (multipart/form)   |                   |                   |
  |                     |                   |                   |
  |                     |--validate_file--->|                   |
  |                     |<--validation OK---|                   |
  |                     |                   |                   |
  |                     |--save temp file-->|                   |
  |                     |                   |                   |
  |                     |-------predict-----|------------------>|
  |                     |                   |                   |
  |                     |                   |                   |
  |                     |<--detections------|<------------------|
  |                     |                   |                   |
  |                     |--cleanup temp---->|                   |
  |                     |                   |                   |
  |<---JSON response----|                   |                   |
  |                     |                   |                   |
```

### 2. Base64 Prediction Flow

```
Client                 API                Utils              Model
  |                     |                   |                   |
  |--POST /predict----->|                   |                   |
  |  /base64 (JSON)     |                   |                   |
  |                     |                   |                   |
  |                     |--validate_base64->|                   |
  |                     |<--validation OK---|                   |
  |                     |                   |                   |
  |                     |--decode to file-->|                   |
  |                     |                   |                   |
  |                     |-------predict-----|------------------>|
  |                     |                   |                   |
  |                     |<--detections------|<------------------|
  |                     |                   |                   |
  |                     |--cleanup-------->|                   |
  |                     |                   |                   |
  |<---JSON response----|                   |                   |
  |                     |                   |                   |
```

---

## Component Details

### API Layer (app.py)
**Responsibilities:**
- Handle HTTP requests/responses
- Route requests to appropriate handlers
- Input validation (via Pydantic)
- Error handling and logging
- CORS management
- API documentation (automatic)

**Key Features:**
- FastAPI framework
- Async request handling
- Automatic validation
- Interactive docs
- Type safety

### Business Logic Layer

#### Model Loader (model_loader.py)
**Responsibilities:**
- Load YOLO model (singleton pattern)
- Run inference
- Process results
- Generate summary statistics

**Key Features:**
- Single model instance (efficient)
- Automatic fallback to backup models
- Detailed detection information
- Material categorization

#### Image Utils (utils/image_utils.py)
**Responsibilities:**
- Image validation
- Base64 encoding/decoding
- Image resizing
- Format conversion
- Metadata extraction

**Key Features:**
- Comprehensive validation
- Multiple format support
- Size limits
- Error handling

#### Config Manager (config.py)
**Responsibilities:**
- Environment variable management
- Default configuration
- Path management
- Class name mappings

**Key Features:**
- Environment-based configuration
- Type safety
- Easy customization
- Material category mappings

### Model Layer
**YOLOv8 Model:**
- 75 detection classes
- 6 material categories
- Pre-trained weights (best.pt)
- Fast inference (CPU/GPU)

---

## Data Flow

### Input Data
```
Image File (JPG/PNG/etc.)
    ↓
Validation (format, size, integrity)
    ↓
Preprocessing (if needed)
    ↓
Model Inference
```

### Output Data
```
Raw Predictions
    ↓
Post-processing (NMS, filtering)
    ↓
Structured Detections
    ↓
Summary Statistics
    ↓
JSON Response
```

---

## Deployment Architecture

### Local Development
```
┌──────────────────────┐
│   Developer Machine  │
│  ┌────────────────┐  │
│  │  Python + venv │  │
│  │   Uvicorn      │  │
│  │   port 8000    │  │
│  └────────────────┘  │
└──────────────────────┘
```

### Docker Deployment
```
┌─────────────────────────────┐
│      Docker Container       │
│  ┌───────────────────────┐  │
│  │   Python 3.10-slim    │  │
│  │   + Dependencies      │  │
│  │   + App Code          │  │
│  │   Uvicorn (port 8000) │  │
│  └───────────────────────┘  │
└─────────────────────────────┘
         ↓
    Port Mapping
         ↓
    Host:8000
```

### Cloud Deployment (e.g., Render)
```
┌────────────────────────────────────┐
│        Cloud Platform              │
│  ┌──────────────────────────────┐  │
│  │  Load Balancer               │  │
│  │         ↓                    │  │
│  │  ┌────────────────────────┐  │  │
│  │  │  App Instance 1        │  │  │
│  │  │  (Auto-scaled)         │  │  │
│  │  └────────────────────────┘  │  │
│  │  ┌────────────────────────┐  │  │
│  │  │  App Instance 2        │  │  │
│  │  │  (Auto-scaled)         │  │  │
│  │  └────────────────────────┘  │  │
│  └──────────────────────────────┘  │
└────────────────────────────────────┘
              ↓
         HTTPS/SSL
              ↓
        Public Internet
```

---

## Security Architecture

```
┌─────────────────────────────────────────┐
│            Security Layers              │
│                                         │
│  1. Input Validation                    │
│     • File type checks                  │
│     • Size limits                       │
│     • Format validation                 │
│                                         │
│  2. CORS Configuration                  │
│     • Allowed origins                   │
│     • Allowed methods                   │
│                                         │
│  3. Error Handling                      │
│     • Safe error messages               │
│     • No sensitive data leaks           │
│                                         │
│  4. Rate Limiting (recommended)         │
│     • Request throttling                │
│     • IP-based limits                   │
│                                         │
│  5. Authentication (optional)           │
│     • API keys                          │
│     • OAuth2                            │
│                                         │
└─────────────────────────────────────────┘
```

---

## Scalability Considerations

### Vertical Scaling
- Increase CPU/RAM
- Add GPU for faster inference
- Optimize model size

### Horizontal Scaling
- Multiple API instances
- Load balancer
- Shared model storage
- Stateless design (already implemented)

### Optimization Options
```
┌──────────────────────────────────────┐
│     Performance Optimizations        │
│                                      │
│  • Model quantization                │
│  • ONNX export                       │
│  • Batch processing                  │
│  • Result caching                    │
│  • CDN for static content            │
│  • Connection pooling                │
│  • Async processing queue            │
└──────────────────────────────────────┘
```

---

## Monitoring & Observability

### Health Checks
```
/health endpoint
    ↓
Checks:
  • API responsive
  • Model loaded
  • Dependencies OK
    ↓
Status: healthy/unhealthy
```

### Logging
```
Request → Log Entry → Console/File
         (timestamp, request_id, 
          status, duration)
```

### Metrics (Future)
- Request count
- Response times
- Error rates
- Model inference times
- Resource usage

---

## Technology Stack Summary

```
┌─────────────────────────────────────┐
│         Frontend/Client             │
│  Web, Mobile, Python, cURL, etc.    │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│         Web Framework               │
│  FastAPI + Uvicorn + Pydantic       │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│       Processing Layer              │
│  OpenCV + Pillow + NumPy            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│         ML Framework                │
│  Ultralytics (YOLOv8) + PyTorch     │
└─────────────────────────────────────┘
```

---

## File Organization

```
deployment/
├── 📄 Core Application
│   ├── app.py              (API endpoints)
│   ├── config.py           (Configuration)
│   └── model_loader.py     (ML inference)
│
├── 🔧 Utilities
│   └── utils/
│       └── image_utils.py  (Image processing)
│
├── 🧪 Testing
│   └── tests/
│       ├── test_api.py     (Test suite)
│       ├── example_client.py
│       └── Postman_Collection.json
│
├── 🐳 Deployment
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── start.bat
│   └── start.sh
│
├── 📚 Documentation
│   ├── README.md
│   ├── QUICKSTART.md
│   ├── DEPLOYMENT_SUMMARY.md
│   └── ARCHITECTURE.md (this file)
│
└── ⚙️ Configuration
    ├── requirements.txt
    ├── .env.example
    └── .gitignore
```

---

## Design Patterns Used

1. **Singleton Pattern**
   - Model loader (single instance)
   - Efficient resource usage

2. **Dependency Injection**
   - Config via environment
   - Testable components

3. **Factory Pattern**
   - Model creation
   - Flexible initialization

4. **Strategy Pattern**
   - Multiple input formats
   - Different processing strategies

5. **Facade Pattern**
   - Simple API interface
   - Complex ML logic hidden

---

## Best Practices Implemented

✅ Clean code & documentation
✅ Type hints throughout
✅ Error handling
✅ Input validation
✅ Logging
✅ Configuration management
✅ Testing examples
✅ API documentation
✅ Modular architecture
✅ Separation of concerns
✅ DRY principle
✅ SOLID principles

---

**This architecture supports:**
- 🚀 Fast development
- 📦 Easy deployment
- 🔧 Simple maintenance
- 📈 Future scaling
- 🛡️ Security
- 📊 Monitoring

---

Built with best practices for production ML systems! 🏗️
