# Submission Checklist

## Pre-Submission Validation

### 1. Environment Setup
- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Python version: 3.8+ verified

### 2. Quick Start Test
```bash
python quick_start.py
```
- [ ] Example runs without errors
- [ ] Consistent backstory: prediction = 1
- [ ] Inconsistent backstory: prediction = 0
- [ ] Output files created in `output/`

### 3. Full Pipeline Test
```bash
python run_pipeline.py --narrative data/examples/narrative.txt --backstory data/examples/backstory_consistent.txt --csv test_results.csv --detailed test_details.json
```
- [ ] Pipeline completes successfully
- [ ] CSV file created and validated
- [ ] Detailed JSON created
- [ ] Validation checks pass (≥80%)

### 4. Code Quality
- [ ] No syntax errors (`python -m py_compile *.py`)
- [ ] All imports resolve
- [ ] No hardcoded paths (use Path objects)
- [ ] Logging enabled for debugging

### 5. Documentation
- [ ] README.md complete and accurate
- [ ] Quick start instructions work
- [ ] CLI usage documented
- [ ] Example commands tested

### 6. Prepare Submission
```bash
python prepare_submission.py
```
- [ ] ZIP file created
- [ ] File size reasonable (< 50MB)
- [ ] Required files included:
  - run_pipeline.py
  - quick_start.py
  - main.py
  - requirements.txt
  - README.md
  - All module directories (ingestion/, reasoning/, models/, etc.)
- [ ] Excluded files verified:
  - No .venv or virtual environment
  - No __pycache__ or .pyc files
  - No large data files
  - No output files

### 7. Final Verification
Extract ZIP to clean directory and test:
```bash
cd /path/to/extracted/zip
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python quick_start.py
```
- [ ] Installation works from scratch
- [ ] Quick start runs successfully
- [ ] All outputs generated correctly

## Validation Checks Expected Results

When running the pipeline, expect to see:

### ✓ Passed Checks
- Long-context handling validated (≥95% coverage)
- Chunk quality validated (reasonable sizes)
- Claim decomposition validated (1-50 claims)
- Retrieval coverage validated (≥80% claims with evidence)
- Prediction stable (≥50% confidence)
- Consistency distribution normal

### ⚠ Acceptable Warnings
- Short narrative (< 1000 chars) - informational only
- Few chunks created - depends on narrative length
- Prediction near threshold - edge case, still valid

### ✗ Should Not See
- Truncation detected (coverage < 95%)
- No chunks created
- No claims extracted
- Retrieval coverage < 50%
- All claims neutral (indicates retrieval failure)

## Submission Files Structure

```
submission.zip
├── run_pipeline.py
├── quick_start.py
├── main.py
├── prepare_submission.py
├── requirements.txt
├── README.md
├── run.bat
├── run.sh
├── configs/
│   └── config.yaml
├── ingestion/
│   ├── __init__.py
│   ├── pathway_ingest.py
│   ├── batch_loader.py
│   └── chunker.py
├── models/
│   ├── __init__.py
│   ├── embedder.py
│   ├── embedding_service.py
│   └── pathway_embeddings.py
├── retrieval/
│   ├── __init__.py
│   ├── vector_store.py
│   └── retriever.py
├── reasoning/
│   ├── __init__.py
│   ├── claim_decomposer.py
│   ├── claim_evidence_mapper.py
│   ├── consistency_evaluator.py
│   ├── global_consistency_classifier.py
│   └── evidence_rationale.py
├── evaluation/
│   ├── __init__.py
│   ├── csv_generator.py
│   └── validation.py
├── data/
│   └── examples/  # Keep structure, minimal example files
└── examples/      # Optional: example scripts
```

## Common Issues and Solutions

### Issue: ImportError
**Solution**: Ensure all `__init__.py` files exist in module directories

### Issue: FileNotFoundError for config
**Solution**: Create `configs/config.yaml` or let pipeline use defaults

### Issue: Validation warnings
**Solution**: Review warnings - most are informational. Critical failures stop execution.

### Issue: Large ZIP file
**Solution**: Run `prepare_submission.py` which excludes unnecessary files

### Issue: Missing dependencies
**Solution**: `pip install -r requirements.txt` in clean environment

## Support Information

For issues or questions:
1. Check README.md Quick Start section
2. Review validation output for specific errors
3. Run with `--verbose` flag for detailed logging
4. Test in clean environment (new virtual environment)

## Submission Details

- **Format**: ZIP archive
- **Max size**: Reasonable (typically < 50MB without large data)
- **Required**: All source code, requirements.txt, README.md
- **Entry point**: `run_pipeline.py` or `quick_start.py`
- **Python version**: 3.8+
- **Dependencies**: Listed in requirements.txt
