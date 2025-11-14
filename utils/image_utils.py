"""
Utility functions for image processing and validation.
"""

import os
import base64
from io import BytesIO
from typing import Optional, Tuple
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from config import ALLOWED_EXTENSIONS, MAX_IMAGE_SIZE


def validate_image_file(file_path: str) -> Tuple[bool, Optional[str]]:
    """
    Validate if a file is a valid image.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if file exists
    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}"
    
    # Check file size
    file_size = os.path.getsize(file_path)
    if file_size > MAX_IMAGE_SIZE:
        return False, f"File size ({file_size} bytes) exceeds maximum allowed size ({MAX_IMAGE_SIZE} bytes)"
    
    if file_size == 0:
        return False, "File is empty"
    
    # Check file extension
    file_ext = Path(file_path).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file extension '{file_ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    
    # Try to load the image
    try:
        img = cv2.imread(file_path)
        if img is None:
            return False, "Could not decode image file. File may be corrupted."
        
        # Check image dimensions
        height, width = img.shape[:2]
        if height < 10 or width < 10:
            return False, f"Image dimensions ({width}x{height}) are too small"
        
        if height > 10000 or width > 10000:
            return False, f"Image dimensions ({width}x{height}) are too large"
            
    except Exception as e:
        return False, f"Error reading image: {str(e)}"
    
    return True, None


def validate_base64_image(base64_string: str) -> Tuple[bool, Optional[str]]:
    """
    Validate a base64 encoded image string.
    
    Args:
        base64_string: Base64 encoded image string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Remove data URL prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        img_data = base64.b64decode(base64_string)
        
        # Check size
        if len(img_data) > MAX_IMAGE_SIZE:
            return False, f"Decoded image size exceeds maximum allowed size"
        
        # Try to open as image
        img = Image.open(BytesIO(img_data))
        img.verify()  # Verify it's a valid image
        
        return True, None
        
    except Exception as e:
        return False, f"Invalid base64 image: {str(e)}"


def base64_to_image(base64_string: str, output_path: str) -> str:
    """
    Convert base64 string to image file.
    
    Args:
        base64_string: Base64 encoded image
        output_path: Path to save the decoded image
        
    Returns:
        Path to the saved image
        
    Raises:
        ValueError: If base64 string is invalid
    """
    try:
        # Remove data URL prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode and save
        img_data = base64.b64decode(base64_string)
        
        with open(output_path, 'wb') as f:
            f.write(img_data)
        
        return output_path
        
    except Exception as e:
        raise ValueError(f"Failed to convert base64 to image: {str(e)}")


def image_to_base64(image_path: str) -> str:
    """
    Convert image file to base64 string.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Base64 encoded string
        
    Raises:
        FileNotFoundError: If image file doesn't exist
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    with open(image_path, 'rb') as f:
        img_data = f.read()
    
    return base64.b64encode(img_data).decode('utf-8')


def resize_image(
    image_path: str, 
    max_size: int = 1920,
    output_path: Optional[str] = None
) -> str:
    """
    Resize image if it's larger than max_size while maintaining aspect ratio.
    
    Args:
        image_path: Path to input image
        max_size: Maximum dimension (width or height)
        output_path: Path to save resized image (optional)
        
    Returns:
        Path to the resized image (or original if no resize needed)
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    height, width = img.shape[:2]
    
    # Check if resize is needed
    if height <= max_size and width <= max_size:
        return image_path
    
    # Calculate new dimensions
    if height > width:
        new_height = max_size
        new_width = int(width * (max_size / height))
    else:
        new_width = max_size
        new_height = int(height * (max_size / width))
    
    # Resize
    resized = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    # Determine output path
    if output_path is None:
        output_path = str(Path(image_path).parent / f"resized_{Path(image_path).name}")
    
    cv2.imwrite(output_path, resized)
    return output_path


def preprocess_image(image_path: str, target_size: Optional[int] = None) -> np.ndarray:
    """
    Preprocess image for model inference.
    
    Args:
        image_path: Path to the image
        target_size: Target size for resizing (optional)
        
    Returns:
        Preprocessed image as numpy array
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    # Convert BGR to RGB (OpenCV uses BGR by default)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Resize if target size specified
    if target_size:
        img = cv2.resize(img, (target_size, target_size))
    
    return img


def get_image_info(image_path: str) -> dict:
    """
    Get detailed information about an image.
    
    Args:
        image_path: Path to the image
        
    Returns:
        Dictionary with image information
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    height, width, channels = img.shape
    file_size = os.path.getsize(image_path)
    file_ext = Path(image_path).suffix.lower()
    
    return {
        "path": image_path,
        "filename": Path(image_path).name,
        "width": width,
        "height": height,
        "channels": channels,
        "format": file_ext.lstrip('.').upper(),
        "size_bytes": file_size,
        "size_mb": round(file_size / (1024 * 1024), 2)
    }
