@echo off
REM Windows batch script to run the pipeline

echo ============================================================
echo Narrative Consistency Classification Pipeline
echo ============================================================

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create it first: python -m venv .venv
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if arguments provided
if "%~1"=="" (
    echo Usage: run.bat [--narrative NARRATIVE] [--backstory BACKSTORY] [OPTIONS]
    echo.
    echo For quick start example:
    echo   run.bat --example
    echo.
    echo For your own data:
    echo   run.bat --narrative story.txt --backstory backstory.txt --csv results.csv
    echo.
    exit /b 1
)

REM Check for example flag
if "%~1"=="--example" (
    echo Running quick start example...
    python quick_start.py
    exit /b %ERRORLEVEL%
)

REM Run pipeline with provided arguments
python run_pipeline.py %*

exit /b %ERRORLEVEL%
