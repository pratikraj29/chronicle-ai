#!/bin/bash
# Run Streamlit web interface

echo "======================================"
echo "Starting Streamlit Web Interface"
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

# Check if streamlit is installed
python -c "import streamlit" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Streamlit not found. Installing..."
    pip install streamlit
fi

echo ""
echo "Starting Streamlit app..."
echo "Open your browser to: http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""

# Run Streamlit
streamlit run app.py
