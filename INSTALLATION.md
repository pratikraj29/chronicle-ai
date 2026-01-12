# Installation and Setup Guide

## Quick Setup (Recommended)

### Windows

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment  
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import pathway, transformers, sentence_transformers; print('✓ All dependencies installed')"

# Run quick start
python quick_start.py
```

### Unix/Linux/Mac

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import pathway, transformers, sentence_transformers; print('✓ All dependencies installed')"

# Run quick start
python quick_start.py
```

## Dependencies

### Core Libraries

- **pathway-ai** (>=0.1.0): Streaming data processing framework
- **transformers** (>=4.30.0): NLP models and tokenizers
- **sentence-transformers** (>=2.2.0): Sentence embedding models
- **torch** (>=2.0.0): Deep learning backend
- **scikit-learn**: Vector operations and metrics
- **pyyaml**: Configuration file parsing
- **numpy**, **pandas**: Data manipulation

### System Requirements

- **Python**: 3.8 or higher (3.9+ recommended)
- **RAM**: 4GB minimum, 8GB+ recommended for large narratives
- **Disk Space**: 2GB for models and dependencies
- **OS**: Windows 10+, Ubuntu 20.04+, macOS 10.15+

## Installation Troubleshooting

### Issue: ModuleNotFoundError: No module named 'pathway'

**Solution**: Install pathway separately before other dependencies:

```bash
pip install pathway-ai
pip install -r requirements.txt
```

### Issue: torch installation fails

**Solution**: Install PyTorch from official website:

```bash
# CPU-only (faster download)
pip install torch --index-url https://download.pytorch.org/whl/cpu

# With CUDA (for GPU support)
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Issue: sentence-transformers downloads slowly

**Cause**: First run downloads ~400MB of model weights

**Solution**: Be patient or pre-download models:

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

### Issue: Virtual environment activation fails

**Windows PowerShell**: Enable script execution:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.venv\Scripts\activate
```

**Windows CMD**: Use `.bat` file:

```cmd
.venv\Scripts\activate.bat
```

## Verification

After installation, run verification tests:

```bash
# Test imports
python -c "from run_pipeline import PipelineRunner; print('✓ Pipeline ready')"

# Test full system
python test_validation.py

# Run example
python quick_start.py
```

Expected output:
```
============================================================
RUNNING COMPREHENSIVE VALIDATION TESTS
============================================================

Testing imports...
✓ All imports successful

Testing example data creation...
✓ Example data created successfully

Testing validation checks...
✓ Validation checks passed

...

============================================================
TEST SUMMARY
============================================================
✓ PASS: imports
✓ PASS: example_data
✓ PASS: validation_checks
✓ PASS: pipeline_execution
✓ PASS: output_formats
✓ PASS: consistency_scenarios
✓ PASS: submission_prep
============================================================
Total: 7 | Passed: 7 | Failed: 0
============================================================

✅ All tests passed! System ready for submission.
```

## Offline Installation

For environments without internet access:

### 1. Download dependencies on connected machine

```bash
pip download -r requirements.txt -d ./dependencies
```

### 2. Transfer `dependencies/` folder to offline machine

### 3. Install from local directory

```bash
pip install --no-index --find-links=./dependencies -r requirements.txt
```

## Docker Installation (Alternative)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "quick_start.py"]
```

Build and run:

```bash
docker build -t nlp-classifier .
docker run -v $(pwd)/output:/app/output nlp-classifier
```

## Development Setup

For development work:

```bash
# Install with dev dependencies
pip install -r requirements.txt
pip install pytest black flake8 mypy

# Run tests
pytest

# Format code
black .

# Type checking
mypy run_pipeline.py
```

## Minimal Installation (Fastest)

For testing without full dependencies:

```bash
# Install only core libraries
pip install transformers sentence-transformers scikit-learn pyyaml numpy pandas

# Skip pathway for basic testing
# (Some streaming features won't work)
```

## Updating Dependencies

```bash
# Update all packages
pip install --upgrade -r requirements.txt

# Update specific package
pip install --upgrade sentence-transformers

# Check for outdated packages
pip list --outdated
```

## Uninstallation

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
# Windows:
rmdir /s .venv

# Unix/Linux/Mac:
rm -rf .venv
```

## Environment Variables

Optional environment variables:

```bash
# Disable oneDNN warnings (TensorFlow)
export TF_ENABLE_ONEDNN_OPTS=0

# Set cache directory for transformers
export TRANSFORMERS_CACHE=/path/to/cache

# Set PyTorch device
export TORCH_DEVICE=cpu  # or cuda
```

## Next Steps

After successful installation:

1. Run quick start: `python quick_start.py`
2. Test with your data: `python run_pipeline.py --narrative your_story.txt --backstory your_backstory.txt`
3. Run validation: `python test_validation.py`
4. Prepare submission: `python prepare_submission.py`

## Support

For installation issues:

1. Check Python version: `python --version` (should be 3.8+)
2. Check pip version: `pip --version` (should be 20.0+)
3. Try clean reinstall:
   ```bash
   deactivate
   rm -rf .venv
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Check system resources (RAM, disk space)
5. Review error messages for specific package failures
