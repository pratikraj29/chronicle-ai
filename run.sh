#!/bin/bash
# Unix/Linux/Mac shell script to run the pipeline

echo "============================================================"
echo "Narrative Consistency Classification Pipeline"
echo "============================================================"

# Check if virtual environment exists
if [ ! -f ".venv/bin/activate" ]; then
    echo "ERROR: Virtual environment not found!"
    echo "Please create it first: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Check if arguments provided
if [ $# -eq 0 ]; then
    echo "Usage: ./run.sh [--narrative NARRATIVE] [--backstory BACKSTORY] [OPTIONS]"
    echo ""
    echo "For quick start example:"
    echo "  ./run.sh --example"
    echo ""
    echo "For your own data:"
    echo "  ./run.sh --narrative story.txt --backstory backstory.txt --csv results.csv"
    echo ""
    exit 1
fi

# Check for example flag
if [ "$1" == "--example" ]; then
    echo "Running quick start example..."
    python quick_start.py
    exit $?
fi

# Run pipeline with provided arguments
python run_pipeline.py "$@"

exit $?
