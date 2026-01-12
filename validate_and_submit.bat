@echo off
REM Comprehensive test and submission script for Windows

echo ======================================
echo COMPREHENSIVE VALIDATION AND SUBMISSION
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

echo Step 1: Running comprehensive validation tests...
echo.
python test_validation.py
if errorlevel 1 (
    echo.
    echo ERROR: Validation tests failed!
    echo Please fix errors before submitting.
    exit /b 1
)

echo.
echo ======================================
echo Step 2: Preparing submission...
echo ======================================
echo.
python prepare_submission.py
if errorlevel 1 (
    echo.
    echo ERROR: Submission preparation failed!
    exit /b 1
)

echo.
echo ======================================
echo SUCCESS: Ready for submission!
echo ======================================
echo.
echo Next steps:
echo 1. Review the generated ZIP file
echo 2. Test in a clean environment (optional but recommended)
echo 3. Submit the ZIP file
echo.

pause
