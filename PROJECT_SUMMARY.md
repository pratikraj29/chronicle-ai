# Project Summary: Character Backstory Causal Validation System

## Overview

The model takes as input a **complete long-form novel** (100k+ words) and a **hypothetical backstory** for one of its main characters. The novel is **ingested in full without summarization**, split into overlapping semantic chunks, and indexed in vector memory using Pathway. 

The backstory is broken into structured claims (early life, beliefs, fears, motivations, assumptions). For each claim, the system retrieves evidence from across the entire novel and analyzes whether the character's later actions, decisions, and outcomes can **logically arise from that proposed past**.

Using constraint-based and causal reasoning, the model checks for **deep narrative incompatibilities**—not just direct contradictions, but whether future behavior would require a different past. The final binary decision is justified with verbatim evidence excerpts grounded in the actual narrative.

## System Architecture

```
Input: Full Novel + Character Backstory (hypothetical)
   ↓
[1] Novel Ingestion via Pathway (overlapping semantic chunks → vector memory)
   ↓
[2] Backstory Decomposition (atomic claims: early life, beliefs, fears, motivations, assumptions)
   ↓
[3] Cross-Novel Retrieval (for each claim, retrieve relevant story passages)
   ↓
[4] Constraint-Based Evaluation (check if character behavior/decisions/outcomes are compatible)
   ↓
[5] Claim Scoring (support/contradiction for each atomic claim)
   ↓
[6] Global Aggregation (strong conflicts make backstory impossible → binary decision)
   ↓
Output: Binary Consistency (0/1) + Verbatim Evidence Excerpts
```

## Key Components

### 1. Novel Ingestion via Pathway
- **Purpose**: Process complete long-form novels (100k+ words) without summarization or truncation
- **Approach**: Full text ingestion → overlapping semantic chunks → vector memory indexing
- **Key Feature**: Any relevant moment in the story can be retrieved later
- **Output**: Vector-indexed chunks preserving paragraph structure
- **Files**: `ingestion/chunker.py`, `ingestion/batch_loader.py`

### 2. Atomic Claim Decomposition
- **Purpose**: Break hypothetical backstory into causally-testable claims
- **Claim Types**: 
  - Early life events (formative experiences)
  - Beliefs (worldviews, convictions)
  - Fears (anxieties, traumas)
  - Motivations (driving goals, desires)
  - Assumptions (implicit expectations)
- **Files**: `reasoning/claim_decomposer.py`

### 3. Cross-Novel Evidence Retrieval
- **Purpose**: For each claim, retrieve relevant passages from across the entire novel
- **Model**: all-MiniLM-L6-v2 (384-dim embeddings)
- **Scope**: Long-range retrieval spanning entire narrative arc
- **Files**: `models/embedding_service.py`, `retrieval/vector_store.py`

### 4. Claim-Evidence Mapping
- **Purpose**: Associate each backstory claim with observed character behaviors/outcomes
- **Features**: Relevance scoring, temporal awareness, shared evidence tracking
- **Files**: `reasoning/claim_evidence_mapper.py`

### 5. Constraint-Based Causal Evaluation
- **Purpose**: Analyze whether character's later actions, decisions, and outcomes can logically arise from proposed past
- **Approach**: Constraint-based and causal reasoning (not surface similarity)
- **Scoring**: -1 (impossible/requires different past) to +1 (logically arises)
- **Deep Incompatibility Checks**:
  - Can behaviors logically arise from proposed beliefs/motivations?
  - Would observed decisions require a different past?
  - Do outcomes align with stated abilities/training?
  - Is temporal causality maintained across narrative?
  - Are there contradictions that make backstory impossible?
- **Files**: `reasoning/consistency_evaluator.py`

### 6. Global Aggregation with Contradiction Veto
- **Purpose**: Determine if backstory can causally produce story events
- **Logic**:
  - Strong contradictions make backstory causally impossible (veto)
  - Absence of conflicts → story remains causally consistent
  - Weighted aggregation (contradictions weighted 3x)
  - Binary threshold: Compatible (1) vs Impossible (0)
- **Files**: `reasoning/global_consistency_classifier.py`

### 7. Verbatim Evidence Rationales
- **Purpose**: Justify judgment with short, verbatim evidence excerpts from the actual narrative
- **Format**: 1-2 sentence excerpts, max 200 chars
- **Grounding**: Decision is grounded in actual narrative, not surface-level plausibility
- **Selection**: Strongest supporting evidence (if consistent) or clearest incompatibility (if inconsistent)
- **Files**: `reasoning/evidence_rationale.py`

### 8. Output Generation
- **Binary**: Single 0 or 1 (for programmatic use)
- **CSV**: story_id, prediction, rationale (hackathon format)
- **JSON**: Complete analysis with all scores and evidence
- **Files**: `evaluation/csv_generator.py`

### 9. Validation System
- **Long-context handling**: Verifies ≥95% coverage (no truncation)
- **Chunk quality**: Validates size distribution
- **Retrieval coverage**: Ensures ≥80% claims have evidence
- **Claim quality**: Validates 1-50 claims extracted
- **Prediction stability**: Checks ≥50% confidence
- **Distribution**: Detects all-neutral (retrieval failure)
- **Files**: `evaluation/validation.py`

### 10. Submission Preparation
- **Purpose**: Package codebase for ZIP submission
- **Includes**: Source code, requirements, docs, run scripts
- **Excludes**: venv, cache, large data, outputs
- **Files**: `prepare_submission.py`

## Pipeline Execution

### Quick Start (Automated Example)
```bash
python quick_start.py
# or
run.bat --example  # Windows
./run.sh --example  # Unix/Linux/Mac
```

### Full Pipeline
```bash
python run_pipeline.py --narrative story.txt --backstory backstory.txt --csv results.csv
```

### Validation & Submission
```bash
# Run all tests and prepare ZIP
validate_and_submit.bat  # Windows
./validate_and_submit.sh  # Unix/Linux/Mac

# Or separately:
python test_validation.py
python prepare_submission.py
```

## Configuration

Default configuration in `configs/config.yaml`:

```yaml
chunking:
  chunk_size: 150
  overlap: 30
  preserve_paragraphs: true

embeddings:
  model_name: "sentence-transformers/all-MiniLM-L6-v2"
  cache_embeddings: true

retrieval:
  top_k: 5
  similarity_threshold: 0.3

reasoning:
  consistency_threshold: 0.3
  contradiction_weight: 3.0
  use_llm: false

rationale:
  max_excerpt_chars: 200
  max_sentences: 2
```

## File Structure

```
.
├── run_pipeline.py              # Main CLI entry point
├── quick_start.py               # Automated example
├── test_validation.py           # Comprehensive tests
├── prepare_submission.py        # ZIP packaging
├── validate_and_submit.bat      # Windows validation script
├── validate_and_submit.sh       # Unix validation script
├── requirements.txt             # Python dependencies
├── README.md                    # User documentation
├── SUBMISSION_CHECKLIST.md      # Pre-submission checklist
├── configs/
│   └── config.yaml              # Default configuration
├── ingestion/
│   ├── chunker.py               # Semantic chunking
│   ├── batch_loader.py          # Batch loading
│   └── pathway_ingest.py        # Pathway streaming
├── models/
│   ├── embedding_service.py     # Embedding generation
│   └── embedder.py              # Base embedder
├── retrieval/
│   ├── vector_store.py          # Vector storage
│   └── retriever.py             # Retrieval logic
├── reasoning/
│   ├── claim_decomposer.py      # Claim extraction
│   ├── claim_evidence_mapper.py # Evidence mapping
│   ├── consistency_evaluator.py # Consistency scoring
│   ├── global_consistency_classifier.py  # Global decision
│   └── evidence_rationale.py    # Rationale extraction
├── evaluation/
│   ├── csv_generator.py         # CSV output
│   └── validation.py            # Sanity checks
└── examples/                    # Example scripts
```

## Dependencies

Core libraries:
- `pathway-ai`: Streaming data processing framework
- `sentence-transformers`: Embedding models
- `transformers`: NLP models
- `torch`: Deep learning backend
- `scikit-learn`: Vector operations
- `pyyaml`: Configuration
- `numpy`, `pandas`: Data manipulation

See `requirements.txt` for complete list with versions.

## Validation Checks

Automatic validation during pipeline execution:

1. **Long-context handling**: Checks for truncation (≥95% coverage)
2. **Chunk quality**: Validates chunk sizes (50-2000 chars)
3. **Claim decomposition**: Ensures 1-50 claims extracted
4. **Retrieval coverage**: Verifies ≥80% claims have evidence
5. **Prediction stability**: Checks ≥50% confidence
6. **Consistency distribution**: Detects suspicious patterns

Example output:
```
============================================================
VALIDATION SUMMARY
============================================================
Passed: 6
Warnings: 0
Failed: 0
============================================================
```

## Output Formats

### 1. Binary Output
```
1
```
Single line: 0 (inconsistent) or 1 (consistent)

### 2. CSV Output (Hackathon Format)
```csv
story_id,prediction,rationale
story_001,1,"She grew up in Portland, where she spent her childhood exploring..."
story_002,0,"The narrative states she studied at MIT, contradicting the backstory claim..."
```

### 3. Detailed JSON Output
```json
{
  "story_id": "story_001",
  "prediction": 1,
  "confidence": 0.85,
  "global_score": 0.67,
  "claim_evaluations": [...],
  "rationales": {...},
  "statistics": {...},
  "validation": {...}
}
```

## Performance Characteristics

- **Narrative Length**: Handles 100k+ words
- **Chunking Speed**: ~1000 words/sec
- **Embedding Speed**: ~100 chunks/sec (CPU)
- **Total Pipeline**: ~10-30 seconds for typical story
- **Memory**: ~500MB-2GB depending on narrative size

## Error Handling

All components include:
- Input validation (file existence, format)
- Graceful degradation (warnings for edge cases)
- Informative error messages
- Automatic recovery where possible
- Exit codes (0=success, 1=failure)

## Extensibility

The system is designed for easy extension:

- **LLM Integration**: Placeholder in consistency evaluator
- **Custom Embeddings**: Swap model in config
- **Additional Heuristics**: Add to consistency evaluator
- **Custom Weights**: Configure in YAML
- **Output Formats**: Easy to add new generators

## Testing

### Automated Tests
```bash
python test_validation.py
```

Tests cover:
- All module imports
- Example data creation
- Full pipeline execution
- Validation checks
- Output formats
- Both consistent/inconsistent scenarios
- Submission preparation

### Manual Testing
```bash
# Run example
python quick_start.py

# Test custom data
python run_pipeline.py --narrative your_story.txt --backstory your_backstory.txt --verbose
```

## Submission Ready

The system includes everything needed for hackathon submission:

1. **One-command execution**: `run.bat --example` or `python quick_start.py`
2. **Automatic setup**: Virtual environment, dependencies handled
3. **Validation**: Comprehensive sanity checks
4. **Clean packaging**: ZIP excludes unnecessary files
5. **Documentation**: Complete README and checklist
6. **Cross-platform**: Works on Windows, Linux, Mac

### Pre-Submission Checklist

1. ✓ Run `python test_validation.py` - all tests pass
2. ✓ Run `python quick_start.py` - example works
3. ✓ Run `python prepare_submission.py` - ZIP created
4. ✓ Test ZIP in clean environment
5. ✓ Review `SUBMISSION_CHECKLIST.md`

### Submission Command
```bash
# Windows
validate_and_submit.bat

# Unix/Linux/Mac
./validate_and_submit.sh
```

This runs all tests, validates the system, and creates a clean ZIP file.

## Support & Troubleshooting

### Common Issues

**ImportError**: Run `pip install -r requirements.txt` in virtual environment

**FileNotFoundError**: Ensure config file exists or let pipeline use defaults

**Low confidence**: Normal for ambiguous cases, check validation warnings

**Large ZIP**: Run `prepare_submission.py` to exclude unnecessary files

### Debugging

Enable verbose logging:
```bash
python run_pipeline.py --narrative story.txt --backstory backstory.txt --verbose
```

Check validation output for specific issues.

## License & Attribution

This system was built for long-context NLP classification tasks, particularly narrative-backstory consistency checking.

**Key Technologies**:
- Pathway (pathway.com) - Streaming data processing
- Sentence Transformers - Embedding models
- Hugging Face - NLP tools

**Author**: [Your name/team]
**Date**: January 2026
**Purpose**: Hackathon submission / Research project
