#!/bin/bash
# Comprehensive test and submission script for Unix/Linux/Mac

set -e  # Exit on error

echo "======================================"
echo "COMPREHENSIVE VALIDATION AND SUBMISSION"
echo "======================================"
echo ""

# Check for virtual environment
if [ ! -f ".venv/bin/activate" ]; then
    echo "ERROR: Virtual environment not found at .venv"
    echo "Please create virtual environment first:"
    echo "  python -m venv .venv"
    echo "  source .venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

echo "Step 1: Running comprehensive validation tests..."
echo ""
python test_validation.py
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Validation tests failed!"
    echo "Please fix errors before submitting."
    exit 1
fi

echo ""
echo "======================================"
echo "Step 2: Preparing submission..."
echo "======================================"
echo ""
python prepare_submission.py
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Submission preparation failed!"
    exit 1
fi

echo ""
echo "======================================"
echo "SUCCESS: Ready for submission!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Review the generated ZIP file"
echo "2. Test in a clean environment (optional but recommended)"
echo "3. Submit the ZIP file"
echo ""
