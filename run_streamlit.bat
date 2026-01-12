@echo off
REM Run Streamlit web interface

echo ======================================
echo Starting Streamlit Web Interface
echo ======================================
echo.

REM Check for virtual environment
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found at .venv
    echo Please create virtual environment first:
    echo   python -m venv .venv
    echo   .venv\Scripts\activate.bat
    echo   pip install -r requirements.txt
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if streamlit is installed
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo Streamlit not found. Installing...
    pip install streamlit
)

echo.
echo Starting Streamlit app...
echo Open your browser to: http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

REM Run Streamlit
streamlit run app.py
