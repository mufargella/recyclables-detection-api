"""
Recyclable Materials Detection API
===================================

A production-ready REST API for detecting recyclable materials using YOLOv8.

Quick Start:
    Windows: python app.py
    Linux/Mac: python3 app.py

Documentation: http://localhost:8000/docs
"""

__version__ = "1.0.0"
__author__ = "ML Engineering Team"
__description__ = "Recyclable Materials Detection API using YOLOv8"

# Make key components available at package level
from config import (
    MODEL_PATH,
    API_HOST,
    API_PORT,
    CONFIDENCE_THRESHOLD,
    CLASS_NAMES,
    MATERIAL_CATEGORIES
)

from model_loader import ModelLoader, ModelPredictor

__all__ = [
    'MODEL_PATH',
    'API_HOST',
    'API_PORT',
    'CONFIDENCE_THRESHOLD',
    'CLASS_NAMES',
    'MATERIAL_CATEGORIES',
    'ModelLoader',
    'ModelPredictor'
]
