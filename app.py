"""
FastAPI REST API for Recyclable Materials Detection.
Provides endpoints for object detection using trained YOLO model.
"""

import os
import logging
import uuid
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException, Form, Query
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from config import (
    API_HOST, API_PORT, API_RELOAD, CORS_ORIGINS,
    UPLOAD_FOLDER, RESULTS_FOLDER, CONFIDENCE_THRESHOLD,
    LOG_LEVEL, LOG_FORMAT
)
from model_loader import ModelPredictor
from utils.image_utils import (
    validate_image_file,
    validate_base64_image,
    base64_to_image,
    get_image_info
)

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Recyclable Materials Detection API",
    description="REST API for detecting and classifying recyclable materials using YOLO object detection",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model predictor
try:
    predictor = ModelPredictor()
    logger.info("✅ Model loaded successfully")
except Exception as e:
    logger.error(f"❌ Failed to load model: {e}")
    raise


# ==================== Pydantic Models ====================

class PredictionRequest(BaseModel):
    """Request model for base64 image prediction."""
    image_base64: str = Field(..., description="Base64 encoded image string")
    confidence: Optional[float] = Field(CONFIDENCE_THRESHOLD, ge=0.0, le=1.0, description="Confidence threshold")
    return_image: Optional[bool] = Field(False, description="Whether to return annotated image")


class Detection(BaseModel):
    """Model for a single detection."""
    detection_id: int
    class_id: int
    class_name: str
    material_category: str
    confidence: float
    bounding_box: dict


class PredictionResponse(BaseModel):
    """Response model for predictions."""
    success: bool
    message: str
    num_detections: int
    detections: List[Detection]
    summary: dict
    image_info: dict
    inference_time_ms: float
    timestamp: str
    annotated_image_base64: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    model_loaded: bool
    timestamp: str
    version: str


# ==================== API Endpoints ====================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Recyclable Materials Detection API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "predict_file": "/predict",
            "predict_base64": "/predict/base64",
            "batch_predict": "/predict/batch",
            "classes": "/classes",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    Returns the status of the API and model.
    """
    return {
        "status": "healthy",
        "model_loaded": predictor is not None,
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/classes", tags=["Information"])
async def get_classes():
    """
    Get all available class names and material categories.
    """
    from config import CLASS_NAMES, MATERIAL_CATEGORIES
    
    return {
        "total_classes": len(CLASS_NAMES),
        "class_names": CLASS_NAMES,
        "material_categories": MATERIAL_CATEGORIES
    }


@app.post("/predict", tags=["Prediction"])
async def predict_image(
    file: UploadFile = File(..., description="Image file to process"),
    confidence: float = Query(CONFIDENCE_THRESHOLD, ge=0.0, le=1.0, description="Confidence threshold"),
    save_annotated: bool = Query(False, description="Save annotated image")
):
    """
    Detect recyclable materials in an uploaded image file.
    
    Args:
        file: Image file (JPG, PNG, etc.)
        confidence: Detection confidence threshold (0.0 to 1.0)
        save_annotated: Whether to save the annotated image
        
    Returns:
        JSON with detection results
    """
    request_id = str(uuid.uuid4())[:8]
    logger.info(f"[{request_id}] Received prediction request for file: {file.filename}")
    
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.content_type}. Must be an image."
            )
        
        # Save uploaded file
        file_ext = Path(file.filename).suffix
        temp_filename = f"{request_id}_{uuid.uuid4().hex[:8]}{file_ext}"
        temp_path = UPLOAD_FOLDER / temp_filename
        
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f"[{request_id}] Saved file to: {temp_path}")
        
        # Validate image
        is_valid, error_msg = validate_image_file(str(temp_path))
        if not is_valid:
            os.remove(temp_path)
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Get image info
        img_info = get_image_info(str(temp_path))
        
        # Run prediction
        result = predictor.predict(
            str(temp_path),
            confidence=confidence,
            save_result=save_annotated
        )
        
        # Generate summary statistics
        summary = predictor.get_summary_statistics(result["detections"])
        
        # Prepare response
        response = {
            "success": True,
            "message": f"Successfully detected {result['num_detections']} objects",
            "num_detections": result["num_detections"],
            "detections": result["detections"],
            "summary": summary,
            "image_info": img_info,
            "inference_time_ms": result["inference_time_ms"],
            "timestamp": datetime.now().isoformat()
        }
        
        # Clean up temp file
        if not save_annotated:
            os.remove(temp_path)
        
        logger.info(f"[{request_id}] Prediction successful: {result['num_detections']} objects detected")
        
        return JSONResponse(content=response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{request_id}] Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/base64", tags=["Prediction"])
async def predict_base64(request: PredictionRequest):
    """
    Detect recyclable materials in a base64 encoded image.
    
    Args:
        request: JSON body with base64 image and parameters
        
    Returns:
        JSON with detection results and optionally annotated image
    """
    request_id = str(uuid.uuid4())[:8]
    logger.info(f"[{request_id}] Received base64 prediction request")
    
    try:
        # Validate base64 image
        is_valid, error_msg = validate_base64_image(request.image_base64)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Save base64 to temporary file
        temp_filename = f"{request_id}_{uuid.uuid4().hex[:8]}.jpg"
        temp_path = UPLOAD_FOLDER / temp_filename
        
        base64_to_image(request.image_base64, str(temp_path))
        logger.info(f"[{request_id}] Decoded base64 image to: {temp_path}")
        
        # Get image info
        img_info = get_image_info(str(temp_path))
        
        # Run prediction
        result = predictor.predict(
            str(temp_path),
            confidence=request.confidence,
            save_result=request.return_image
        )
        
        # Generate summary statistics
        summary = predictor.get_summary_statistics(result["detections"])
        
        # Prepare response
        response = {
            "success": True,
            "message": f"Successfully detected {result['num_detections']} objects",
            "num_detections": result["num_detections"],
            "detections": result["detections"],
            "summary": summary,
            "image_info": img_info,
            "inference_time_ms": result["inference_time_ms"],
            "timestamp": datetime.now().isoformat()
        }
        
        # Add annotated image if requested
        if request.return_image:
            from utils.image_utils import image_to_base64
            result_path = RESULTS_FOLDER / f"result_{temp_filename}"
            if result_path.exists():
                response["annotated_image_base64"] = image_to_base64(str(result_path))
        
        # Clean up
        os.remove(temp_path)
        
        logger.info(f"[{request_id}] Prediction successful: {result['num_detections']} objects detected")
        
        return JSONResponse(content=response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{request_id}] Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/batch", tags=["Prediction"])
async def predict_batch(
    files: List[UploadFile] = File(..., description="Multiple image files"),
    confidence: float = Query(CONFIDENCE_THRESHOLD, ge=0.0, le=1.0)
):
    """
    Batch prediction on multiple images.
    
    Args:
        files: List of image files
        confidence: Detection confidence threshold
        
    Returns:
        JSON with results for all images
    """
    request_id = str(uuid.uuid4())[:8]
    logger.info(f"[{request_id}] Received batch prediction request for {len(files)} files")
    
    if len(files) > 20:
        raise HTTPException(
            status_code=400,
            detail="Maximum 20 images allowed in batch request"
        )
    
    results = []
    temp_files = []
    
    try:
        # Process each file
        for idx, file in enumerate(files):
            try:
                # Save file
                file_ext = Path(file.filename).suffix
                temp_filename = f"{request_id}_{idx}_{uuid.uuid4().hex[:8]}{file_ext}"
                temp_path = UPLOAD_FOLDER / temp_filename
                temp_files.append(temp_path)
                
                with open(temp_path, "wb") as buffer:
                    content = await file.read()
                    buffer.write(content)
                
                # Validate and predict
                is_valid, error_msg = validate_image_file(str(temp_path))
                if not is_valid:
                    results.append({
                        "filename": file.filename,
                        "success": False,
                        "error": error_msg
                    })
                    continue
                
                result = predictor.predict(str(temp_path), confidence=confidence)
                result["filename"] = file.filename
                results.append(result)
                
            except Exception as e:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": str(e)
                })
        
        # Clean up temp files
        for temp_file in temp_files:
            if temp_file.exists():
                os.remove(temp_file)
        
        # Calculate overall statistics
        total_detections = sum(r.get("num_detections", 0) for r in results if r.get("success", False))
        successful = sum(1 for r in results if r.get("success", False))
        
        logger.info(f"[{request_id}] Batch prediction complete: {successful}/{len(files)} successful")
        
        return {
            "success": True,
            "total_images": len(files),
            "successful": successful,
            "failed": len(files) - successful,
            "total_detections": total_detections,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        # Clean up on error
        for temp_file in temp_files:
            if temp_file.exists():
                os.remove(temp_file)
        
        logger.error(f"[{request_id}] Batch prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")


# ==================== Main ====================

if __name__ == "__main__":
    logger.info(f"Starting API server on {API_HOST}:{API_PORT}")
    logger.info(f"Documentation available at: http://{API_HOST}:{API_PORT}/docs")
    
    uvicorn.run(
        "app:app",
        host=API_HOST,
        port=API_PORT,
        reload=API_RELOAD,
        log_level=LOG_LEVEL.lower()
    )
