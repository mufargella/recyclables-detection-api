#!/bin/bash
# Startup script for Linux/Mac
# Run this to start the API server

echo "========================================"
echo "Recyclable Materials Detection API"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update requirements
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "========================================"
echo "Starting API Server..."
echo "========================================"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""

# Start the server
python app.py
