"""
Configuration file for the ML model deployment.
Handles environment variables and application settings.
"""

import os
from pathlib import Path
from typing import List

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Model Configuration
MODEL_PATH = os.getenv(
    "MODEL_PATH", 
    str(BASE_DIR / "yolov8_custom" / "train" / "weights" / "best.pt")
)

# Backup model paths
BACKUP_MODEL_PATHS = [
    str(BASE_DIR / "yolov8_custom" / "train" / "weights" / "last.pt"),
    str(BASE_DIR / "yolov8n.pt"),
]

# Data Configuration
DATA_YAML_PATH = os.getenv(
    "DATA_YAML_PATH",
    str(BASE_DIR / "splitted" / "data.yaml")
)

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_RELOAD = os.getenv("API_RELOAD", "False").lower() == "true"

# Model Inference Configuration
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.25"))
IOU_THRESHOLD = float(os.getenv("IOU_THRESHOLD", "0.45"))
MAX_DETECTIONS = int(os.getenv("MAX_DETECTIONS", "100"))

# Image Configuration
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp', '.tiff'}
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", "10485760"))  # 10MB in bytes
IMAGE_SIZE = int(os.getenv("IMAGE_SIZE", "640"))  # YOLO inference size

# Upload Configuration
UPLOAD_FOLDER = Path(__file__).resolve().parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
RESULTS_FOLDER = Path(__file__).resolve().parent / "results"
RESULTS_FOLDER.mkdir(exist_ok=True)

# CORS Configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Class names (75 recyclable material classes)
CLASS_NAMES: List[str] = [
    'cardboard_bags', 'cardboard_boxes', 'cardboard_cups', 'cardboard_holders',
    'glass_bottle_medium', 'glass_bottle_small', 'glass_cup', 'glass_jar', 'glass_jug',
    'AL_foil', 'chair_iron', 'door_handle_iron', 'fan_iron', 'kettle_AL',
    'large_can_AL', 'large_cooking_pan_AL', 'large_fork_AL', 'large_knife_AL',
    'large_spoon_AL', 'medium_fork_AL', 'medium_spoon_AL', 'refrigerator_iron',
    'small_can_AL', 'small_cooking_pan_AL', 'small_fork_AL', 'small_knife_AL',
    'small_spoon_AL', 'stove_iron', 'table_iron', 'tap_iron', 'washer_machine_iron',
    'Cartoon_paper', 'Tissue_Paper', 'newspapers', 'paper',
    'plastic_bags', 'plastic_bottles_large', 'plastic_bottles_medium',
    'plastic_bottles_small', 'plastic_boxes', 'plastic_chairs', 'plastic_cups',
    'plastic_utensils',
    'child_chemise', 'child_dress', 'child_jacket', 'child_pullover',
    'child_short', 'child_skirt', 'child_t_shirt', 'child_trouser',
    'men_chemise', 'men_jacket', 'men_pullover', 'men_short', 'men_t_shirt',
    'men_trouser',
    'women_blouse', 'women_chemise', 'women_gloves', 'women_jacket',
    'women_pullover', 'women_scarves', 'women_skirt', 'women_socks',
    'women_summer_dress', 'women_trousers', 'women_winter_dress',
    'King&Queen bed', 'Tall chair', 'closet', 'dining table', 'full bed',
    'seat', 'side table'
]

# Material categories mapping
MATERIAL_CATEGORIES = {
    'cardboard': ['cardboard_bags', 'cardboard_boxes', 'cardboard_cups', 'cardboard_holders'],
    'glass': ['glass_bottle_medium', 'glass_bottle_small', 'glass_cup', 'glass_jar', 'glass_jug'],
    'metal': ['AL_foil', 'chair_iron', 'door_handle_iron', 'fan_iron', 'kettle_AL',
              'large_can_AL', 'large_cooking_pan_AL', 'large_fork_AL', 'large_knife_AL',
              'large_spoon_AL', 'medium_fork_AL', 'medium_spoon_AL', 'refrigerator_iron',
              'small_can_AL', 'small_cooking_pan_AL', 'small_fork_AL', 'small_knife_AL',
              'small_spoon_AL', 'stove_iron', 'table_iron', 'tap_iron', 'washer_machine_iron'],
    'paper': ['Cartoon_paper', 'Tissue_Paper', 'newspapers', 'paper'],
    'plastic': ['plastic_bags', 'plastic_bottles_large', 'plastic_bottles_medium',
                'plastic_bottles_small', 'plastic_boxes', 'plastic_chairs', 'plastic_cups',
                'plastic_utensils'],
    'textile': ['child_chemise', 'child_dress', 'child_jacket', 'child_pullover',
                'child_short', 'child_skirt', 'child_t_shirt', 'child_trouser',
                'men_chemise', 'men_jacket', 'men_pullover', 'men_short', 'men_t_shirt',
                'men_trouser', 'women_blouse', 'women_chemise', 'women_gloves', 'women_jacket',
                'women_pullover', 'women_scarves', 'women_skirt', 'women_socks',
                'women_summer_dress', 'women_trousers', 'women_winter_dress'],
    'wood': ['King&Queen bed', 'Tall chair', 'closet', 'dining table', 'full bed',
             'seat', 'side table']
}


def get_material_category(class_name: str) -> str:
    """Get the material category for a given class name."""
    for category, classes in MATERIAL_CATEGORIES.items():
        if class_name in classes:
            return category
    return 'unknown'
