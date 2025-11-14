"""
Model loader and inference module.
Handles YOLO model loading and prediction functionality.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path

import numpy as np
from ultralytics import YOLO
import cv2

from config import (
    MODEL_PATH, 
    BACKUP_MODEL_PATHS, 
    CONFIDENCE_THRESHOLD,
    IOU_THRESHOLD,
    MAX_DETECTIONS,
    IMAGE_SIZE,
    get_material_category
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelLoader:
    """
    Singleton class to load and manage the YOLO model.
    Ensures the model is loaded only once for efficiency.
    """
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize the model loader."""
        if self._model is None:
            self._model = self._load_model()

    def _load_model(self) -> YOLO:
        """
        Load the YOLO model from the specified path.
        Tries backup paths if the primary path fails.
        
        Returns:
            YOLO: Loaded YOLO model
            
        Raises:
            FileNotFoundError: If no valid model file is found
        """
        # Try primary model path
        if os.path.exists(MODEL_PATH):
            try:
                logger.info(f"Loading model from: {MODEL_PATH}")
                model = YOLO(MODEL_PATH)
                logger.info("✅ Model loaded successfully!")
                return model
            except Exception as e:
                logger.error(f"Failed to load model from {MODEL_PATH}: {e}")
        else:
            logger.warning(f"Primary model not found at: {MODEL_PATH}")

        # Try backup paths
        for backup_path in BACKUP_MODEL_PATHS:
            if os.path.exists(backup_path):
                try:
                    logger.info(f"Attempting backup model: {backup_path}")
                    model = YOLO(backup_path)
                    logger.info("✅ Backup model loaded successfully!")
                    return model
                except Exception as e:
                    logger.error(f"Failed to load backup model from {backup_path}: {e}")
                    continue

        # No valid model found
        raise FileNotFoundError(
            f"Could not load model. Tried paths:\n"
            f"  - {MODEL_PATH}\n" +
            "\n".join(f"  - {path}" for path in BACKUP_MODEL_PATHS)
        )

    @property
    def model(self) -> YOLO:
        """Get the loaded model instance."""
        return self._model

    def get_class_names(self) -> Dict[int, str]:
        """
        Get the class names from the model.
        
        Returns:
            Dict[int, str]: Dictionary mapping class IDs to names
        """
        return self._model.names


class ModelPredictor:
    """
    Handles model predictions and result processing.
    """

    def __init__(self):
        """Initialize the predictor with a loaded model."""
        self.model_loader = ModelLoader()
        self.model = self.model_loader.model
        self.class_names = self.model_loader.get_class_names()

    def predict(
        self,
        image_path: str,
        confidence: float = CONFIDENCE_THRESHOLD,
        iou: float = IOU_THRESHOLD,
        save_result: bool = False,
        result_path: Optional[str] = None
    ) -> Dict:
        """
        Run prediction on an image.
        
        Args:
            image_path: Path to the input image
            confidence: Confidence threshold for detections (0-1)
            iou: IoU threshold for NMS
            save_result: Whether to save the annotated image
            result_path: Path to save the result image
            
        Returns:
            Dict containing:
                - num_detections: Number of objects detected
                - detections: List of detection dictionaries
                - image_shape: Original image dimensions
                - inference_time: Time taken for inference (ms)
                
        Raises:
            FileNotFoundError: If image file doesn't exist
            ValueError: If image cannot be loaded
        """
        # Validate image path
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Load image to verify it's valid
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")

        img_height, img_width = img.shape[:2]
        logger.info(f"Processing image: {image_path} ({img_width}x{img_height})")

        try:
            # Run inference
            results = self.model.predict(
                source=image_path,
                conf=confidence,
                iou=iou,
                max_det=MAX_DETECTIONS,
                imgsz=IMAGE_SIZE,
                verbose=False
            )[0]

            # Extract detections
            detections = self._process_results(results)

            # Save annotated image if requested
            if save_result:
                self._save_annotated_image(results, img, result_path)

            return {
                "success": True,
                "num_detections": len(detections),
                "detections": detections,
                "image_shape": {
                    "width": img_width,
                    "height": img_height
                },
                "inference_time_ms": results.speed.get('inference', 0)
            }

        except Exception as e:
            logger.error(f"Prediction error: {e}")
            raise

    def _process_results(self, results) -> List[Dict]:
        """
        Process YOLO results into a structured format.
        
        Args:
            results: YOLO results object
            
        Returns:
            List of detection dictionaries
        """
        detections = []

        if results.boxes is None or len(results.boxes) == 0:
            logger.info("No objects detected")
            return detections

        boxes = results.boxes
        for i, box in enumerate(boxes):
            # Get class information
            class_id = int(box.cls[0])
            class_name = self.class_names.get(class_id, f"unknown_{class_id}")
            confidence = float(box.conf[0])

            # Get bounding box coordinates (xyxy format)
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            # Calculate box dimensions
            width = x2 - x1
            height = y2 - y1
            area = width * height

            # Get material category
            material_category = get_material_category(class_name)

            detection = {
                "detection_id": i + 1,
                "class_id": class_id,
                "class_name": class_name,
                "material_category": material_category,
                "confidence": round(confidence, 4),
                "bounding_box": {
                    "x1": round(x1, 2),
                    "y1": round(y1, 2),
                    "x2": round(x2, 2),
                    "y2": round(y2, 2),
                    "width": round(width, 2),
                    "height": round(height, 2),
                    "area": round(area, 2)
                }
            }
            detections.append(detection)

        logger.info(f"Detected {len(detections)} objects")
        return detections

    def _save_annotated_image(
        self, 
        results, 
        original_img: np.ndarray, 
        result_path: Optional[str] = None
    ) -> str:
        """
        Save the annotated image with bounding boxes.
        
        Args:
            results: YOLO results object
            original_img: Original image array
            result_path: Path to save the annotated image
            
        Returns:
            str: Path where the image was saved
        """
        from config import RESULTS_FOLDER

        # Generate annotated image
        annotated_img = results.plot()

        # Determine save path
        if result_path is None:
            result_path = RESULTS_FOLDER / f"result_{Path(results.path).name}"
        
        # Save image
        cv2.imwrite(str(result_path), annotated_img)
        logger.info(f"Annotated image saved to: {result_path}")
        
        return str(result_path)

    def predict_batch(
        self, 
        image_paths: List[str],
        confidence: float = CONFIDENCE_THRESHOLD
    ) -> List[Dict]:
        """
        Run predictions on multiple images.
        
        Args:
            image_paths: List of image paths
            confidence: Confidence threshold
            
        Returns:
            List of prediction results
        """
        results = []
        for img_path in image_paths:
            try:
                result = self.predict(img_path, confidence=confidence)
                result["image_path"] = img_path
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process {img_path}: {e}")
                results.append({
                    "success": False,
                    "image_path": img_path,
                    "error": str(e)
                })
        return results

    def get_summary_statistics(self, detections: List[Dict]) -> Dict:
        """
        Generate summary statistics from detections.
        
        Args:
            detections: List of detection dictionaries
            
        Returns:
            Dictionary with summary statistics
        """
        if not detections:
            return {
                "total_objects": 0,
                "categories": {},
                "classes": {}
            }

        # Count by category
        category_counts = {}
        class_counts = {}

        for det in detections:
            category = det["material_category"]
            class_name = det["class_name"]

            category_counts[category] = category_counts.get(category, 0) + 1
            class_counts[class_name] = class_counts.get(class_name, 0) + 1

        return {
            "total_objects": len(detections),
            "categories": category_counts,
            "classes": class_counts,
            "average_confidence": round(
                sum(d["confidence"] for d in detections) / len(detections), 4
            )
        }


# Initialize model on module import (singleton pattern ensures single load)
try:
    _model_loader = ModelLoader()
    logger.info("Model initialization successful")
except Exception as e:
    logger.error(f"Failed to initialize model: {e}")
    raise
