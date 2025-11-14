"""
Example Python client for the Recyclable Materials Detection API.
Demonstrates how to use the API from Python applications.
"""

import requests
import base64
import json
from pathlib import Path
from typing import Optional, List, Dict


class RecyclablesDetectionClient:
    """Client for interacting with the Recyclable Materials Detection API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the API client.
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url.rstrip('/')
        
    def health_check(self) -> Dict:
        """Check API health status."""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_classes(self) -> Dict:
        """Get all available detection classes."""
        response = requests.get(f"{self.base_url}/classes")
        response.raise_for_status()
        return response.json()
    
    def predict_file(
        self, 
        image_path: str, 
        confidence: float = 0.25,
        save_annotated: bool = False
    ) -> Dict:
        """
        Predict objects in an image file.
        
        Args:
            image_path: Path to the image file
            confidence: Confidence threshold (0.0-1.0)
            save_annotated: Whether to save annotated image
            
        Returns:
            Dictionary with prediction results
        """
        if not Path(image_path).exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            params = {
                'confidence': confidence,
                'save_annotated': save_annotated
            }
            
            response = requests.post(
                f"{self.base_url}/predict",
                files=files,
                params=params
            )
            response.raise_for_status()
            return response.json()
    
    def predict_base64(
        self, 
        image_path: Optional[str] = None,
        image_base64: Optional[str] = None,
        confidence: float = 0.25,
        return_image: bool = False
    ) -> Dict:
        """
        Predict objects using base64 encoded image.
        
        Args:
            image_path: Path to image file (will be encoded to base64)
            image_base64: Pre-encoded base64 string (if image_path not provided)
            confidence: Confidence threshold (0.0-1.0)
            return_image: Whether to return annotated image
            
        Returns:
            Dictionary with prediction results
        """
        if image_base64 is None:
            if image_path is None:
                raise ValueError("Either image_path or image_base64 must be provided")
            
            with open(image_path, 'rb') as f:
                image_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        payload = {
            "image_base64": image_base64,
            "confidence": confidence,
            "return_image": return_image
        }
        
        response = requests.post(
            f"{self.base_url}/predict/base64",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def predict_batch(
        self, 
        image_paths: List[str],
        confidence: float = 0.25
    ) -> Dict:
        """
        Predict objects in multiple images.
        
        Args:
            image_paths: List of image file paths
            confidence: Confidence threshold (0.0-1.0)
            
        Returns:
            Dictionary with batch prediction results
        """
        files = []
        for path in image_paths:
            if not Path(path).exists():
                print(f"Warning: Image not found: {path}")
                continue
            files.append(
                ('files', (Path(path).name, open(path, 'rb'), 'image/jpeg'))
            )
        
        if not files:
            raise ValueError("No valid image files provided")
        
        try:
            response = requests.post(
                f"{self.base_url}/predict/batch",
                files=files,
                params={'confidence': confidence}
            )
            response.raise_for_status()
            return response.json()
        finally:
            # Close file handles
            for _, (_, f, _) in files:
                f.close()


def example_usage():
    """Example usage of the API client."""
    
    # Initialize client
    client = RecyclablesDetectionClient("http://localhost:8000")
    
    # 1. Check health
    print("Checking API health...")
    health = client.health_check()
    print(f"Status: {health['status']}")
    print()
    
    # 2. Get available classes
    print("Getting available classes...")
    classes = client.get_classes()
    print(f"Total classes: {classes['total_classes']}")
    print(f"Categories: {list(classes['material_categories'].keys())}")
    print()
    
    # 3. Predict from file
    # UPDATE THIS PATH
    test_image = "../splitted/test/images/sample.jpg"
    
    if Path(test_image).exists():
        print(f"Predicting objects in {test_image}...")
        result = client.predict_file(test_image, confidence=0.25)
        
        print(f"Found {result['num_detections']} objects:")
        for det in result['detections'][:5]:
            print(f"  - {det['class_name']} ({det['material_category']}) "
                  f"- Confidence: {det['confidence']:.2%}")
        print()
        
        # 4. Predict using base64
        print("Testing base64 prediction...")
        result = client.predict_base64(image_path=test_image)
        print(f"Found {result['num_detections']} objects")
        print()
    else:
        print(f"Test image not found: {test_image}")
        print("Please update the path to test predictions")


if __name__ == "__main__":
    example_usage()
