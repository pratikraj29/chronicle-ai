@echo off
echo ====================================
echo   Narrative Consistency Engine
echo   Starting Backend API Server
echo ====================================
echo.

cd backend
echo Starting FastAPI on http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
python api.py

pause
