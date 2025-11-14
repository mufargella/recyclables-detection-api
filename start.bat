# Startup script for Windows
# Run this to start the API server

@echo off
echo ========================================
echo Recyclable Materials Detection API
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update requirements
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Starting API Server...
echo ========================================
echo.
echo API Documentation: http://localhost:8000/docs
echo.

REM Start the server
python app.py

pause
