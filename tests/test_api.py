"""
Test script for the Recyclable Materials Detection API.
Includes examples for testing all endpoints.
"""

import requests
import base64
import json
from pathlib import Path


# Configuration
API_BASE_URL = "http://localhost:8000"


def test_health():
    """Test the health check endpoint."""
    print("\n" + "="*60)
    print("Testing Health Check Endpoint")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()


def test_get_classes():
    """Test the classes endpoint."""
    print("\n" + "="*60)
    print("Testing Get Classes Endpoint")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/classes")
    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Total Classes: {data['total_classes']}")
    print(f"Material Categories: {list(data['material_categories'].keys())}")
    return data


def test_predict_file(image_path: str):
    """
    Test prediction with file upload.
    
    Args:
        image_path: Path to test image file
    """
    print("\n" + "="*60)
    print("Testing File Upload Prediction")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"Error: Image file not found: {image_path}")
        return None
    
    # Prepare file
    with open(image_path, 'rb') as f:
        files = {'file': (Path(image_path).name, f, 'image/jpeg')}
        params = {
            'confidence': 0.25,
            'save_annotated': False
        }
        
        response = requests.post(
            f"{API_BASE_URL}/predict",
            files=files,
            params=params
        )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success!")
        print(f"Number of Detections: {data['num_detections']}")
        print(f"Inference Time: {data['inference_time_ms']:.2f} ms")
        
        if data['detections']:
            print(f"\nDetected Objects:")
            for det in data['detections'][:5]:  # Show first 5
                print(f"  - {det['class_name']} ({det['material_category']}) "
                      f"- Confidence: {det['confidence']:.2%}")
            
            if len(data['detections']) > 5:
                print(f"  ... and {len(data['detections']) - 5} more")
        
        print(f"\nSummary by Category:")
        for category, count in data['summary']['categories'].items():
            print(f"  - {category}: {count}")
        
        return data
    else:
        print(f"❌ Error: {response.json()}")
        return None


def test_predict_base64(image_path: str):
    """
    Test prediction with base64 encoded image.
    
    Args:
        image_path: Path to test image file
    """
    print("\n" + "="*60)
    print("Testing Base64 Prediction")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"Error: Image file not found: {image_path}")
        return None
    
    # Encode image to base64
    with open(image_path, 'rb') as f:
        image_data = f.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
    
    # Prepare request
    payload = {
        "image_base64": image_base64,
        "confidence": 0.25,
        "return_image": False
    }
    
    response = requests.post(
        f"{API_BASE_URL}/predict/base64",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success!")
        print(f"Number of Detections: {data['num_detections']}")
        print(f"Inference Time: {data['inference_time_ms']:.2f} ms")
        
        if data['detections']:
            print(f"\nDetected Objects:")
            for det in data['detections'][:3]:  # Show first 3
                print(f"  - {det['class_name']} - {det['confidence']:.2%}")
        
        return data
    else:
        print(f"❌ Error: {response.json()}")
        return None


def test_batch_predict(image_paths: list):
    """
    Test batch prediction with multiple images.
    
    Args:
        image_paths: List of image file paths
    """
    print("\n" + "="*60)
    print("Testing Batch Prediction")
    print("="*60)
    
    # Filter existing files
    valid_paths = [p for p in image_paths if Path(p).exists()]
    
    if not valid_paths:
        print("Error: No valid image files found")
        return None
    
    print(f"Processing {len(valid_paths)} images...")
    
    # Prepare files
    files = []
    for path in valid_paths:
        files.append(
            ('files', (Path(path).name, open(path, 'rb'), 'image/jpeg'))
        )
    
    params = {'confidence': 0.25}
    
    response = requests.post(
        f"{API_BASE_URL}/predict/batch",
        files=files,
        params=params
    )
    
    # Close file handles
    for _, (_, f, _) in files:
        f.close()
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success!")
        print(f"Total Images: {data['total_images']}")
        print(f"Successful: {data['successful']}")
        print(f"Failed: {data['failed']}")
        print(f"Total Detections: {data['total_detections']}")
        
        return data
    else:
        print(f"❌ Error: {response.json()}")
        return None


def generate_curl_examples():
    """Generate curl command examples."""
    print("\n" + "="*60)
    print("CURL Command Examples")
    print("="*60)
    
    print("\n1. Health Check:")
    print(f'curl -X GET "{API_BASE_URL}/health"')
    
    print("\n2. Get Classes:")
    print(f'curl -X GET "{API_BASE_URL}/classes"')
    
    print("\n3. Predict with File Upload:")
    print(f'curl -X POST "{API_BASE_URL}/predict?confidence=0.25" \\')
    print('  -F "file=@/path/to/your/image.jpg"')
    
    print("\n4. Predict with Base64:")
    print(f'curl -X POST "{API_BASE_URL}/predict/base64" \\')
    print('  -H "Content-Type: application/json" \\')
    print('  -d \'{"image_base64": "BASE64_STRING_HERE", "confidence": 0.25}\'')
    
    print("\n5. Batch Predict:")
    print(f'curl -X POST "{API_BASE_URL}/predict/batch?confidence=0.25" \\')
    print('  -F "files=@image1.jpg" \\')
    print('  -F "files=@image2.jpg"')


def main():
    """Run all tests."""
    print("="*60)
    print("Recyclable Materials Detection API - Test Suite")
    print("="*60)
    print(f"API Base URL: {API_BASE_URL}")
    
    # Test 1: Health Check
    try:
        test_health()
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        print("\n⚠️  Make sure the API server is running!")
        print("   Run: python app.py")
        return
    
    # Test 2: Get Classes
    try:
        test_get_classes()
    except Exception as e:
        print(f"❌ Get classes failed: {e}")
    
    # Test 3: File Upload Prediction
    # UPDATE THIS PATH to point to a test image
    test_image = "../splitted/test/images/sample.jpg"  # Change this!
    
    print(f"\n⚠️  Note: Update 'test_image' path in script to test prediction endpoints")
    print(f"   Current path: {test_image}")
    
    if Path(test_image).exists():
        try:
            test_predict_file(test_image)
        except Exception as e:
            print(f"❌ File prediction failed: {e}")
        
        try:
            test_predict_base64(test_image)
        except Exception as e:
            print(f"❌ Base64 prediction failed: {e}")
    else:
        print(f"\n⚠️  Test image not found: {test_image}")
        print("   Please update the path to a valid image file")
    
    # Show curl examples
    generate_curl_examples()
    
    print("\n" + "="*60)
    print("Test Suite Complete!")
    print("="*60)
    print(f"\n📖 Interactive API docs: {API_BASE_URL}/docs")
    print(f"📖 ReDoc documentation: {API_BASE_URL}/redoc")


if __name__ == "__main__":
    main()
