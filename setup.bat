@echo off
echo ====================================
echo   Narrative Consistency Engine
echo   Complete Setup Script
echo ====================================
echo.
echo This will install all dependencies...
echo.
pause

echo.
echo [1/2] Installing Python dependencies...
pip install fastapi uvicorn[standard] pydantic python-multipart

echo.
echo [2/2] Installing Node.js dependencies...
cd frontend
call npm install

echo.
echo ====================================
echo   Setup Complete!
echo ====================================
echo.
echo To start the application:
echo   1. Run: start-backend.bat
echo   2. Run: start-frontend.bat (in a new terminal)
echo.
pause
