# Character Backstory Causal Validation System

A long-context NLP system that determines whether a proposed character backstory can logically and causally produce the events observed in a full-length novel. The system uses constraint-based reasoning over narrative structure rather than surface-level similarity matching.

## Overview

### Input
The model takes two inputs:
1. **Complete long-form novel** containing over 100,000 words
2. **Hypothetical backstory** for one of the novel's main characters

### Process

The novel is **ingested in full without summarization** and stored using Pathway, where it is split into overlapping semantic chunks and indexed in a vector memory so that any relevant moment can be retrieved later.

The backstory is broken into **structured claims** about the character's early life, beliefs, fears, motivations, and assumptions about the world. For each claim, the system retrieves evidence from across the entire novel and analyzes whether the character's later actions, decisions, and outcomes can **logically arise from that proposed past**.

Using **constraint-based and causal reasoning**, the model checks not just for direct contradictions but for **deeper narrative incompatibilities**—such as whether the future behavior of the character would require a different past.

### Output

All claim-level results are combined to produce a **final binary decision** (consistent/inconsistent). The system outputs **short, verbatim evidence excerpts** to justify its judgment, ensuring the decision is grounded in the actual narrative rather than surface-level plausibility

📖 **Read [CAUSAL_VALIDATION.md](CAUSAL_VALIDATION.md) for detailed explanation of the causal reasoning approach.**

## Quick Start

### Web Interface (Streamlit)

Launch the interactive web interface for easy testing:

```bash
# Windows
run_streamlit.bat

# Unix/Linux/Mac
chmod +x run_streamlit.sh
./run_streamlit.sh
```

Then open your browser to **http://localhost:8501**

**Features:**
- 📝 Use example data or upload your own files
- ✏️ Paste text directly in the browser
- 📊 View results with interactive visualizations
- ✓ See validation checks in real-time
- 🔍 Explore detailed decision explanations

### Automated Testing and Validation

Run comprehensive tests before submission:

```bash
# Windows
validate_and_submit.bat

# Unix/Linux/Mac
chmod +x validate_and_submit.sh
./validate_and_submit.sh
```

This will:
1. Run all validation tests
2. Check pipeline correctness
3. Prepare submission ZIP
4. Verify all requirements

### Option 1: Run Example (Recommended)

```bash
# Windows
run.bat --example

# Linux/Mac
chmod +x run.sh
./run.sh --example
```

### Option 2: Run on Your Data

```bash
# Windows
run.bat --narrative your_story.txt --backstory your_backstory.txt --csv results.csv

# Linux/Mac
./run.sh --narrative your_story.txt --backstory your_backstory.txt --csv results.csv

# Or directly with Python
python run_pipeline.py --narrative your_story.txt --backstory your_backstory.txt --csv results.csv
```

## Installation

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run quick start
python quick_start.py
```

## Key Features

- **🧠 Causal Reasoning**: Validates if character past can produce observed story events
- **📚 Long-Context Processing**: Ingests entire novels using Pathway framework
- **🔬 Atomic Claim Decomposition**: Breaks backstories into beliefs, fears, motivations, assumptions
- **🎯 Constraint-Based Validation**: Checks behavioral/decision compatibility with proposed past
- **⚖️ Contradiction Detection**: Strong conflicts veto consistency regardless of support
- **📝 Evidence Rationales**: Verbatim excerpts justify binary decisions
- **🌐 Web Interface**: Interactive Streamlit UI for testing
- **🔄 Cross-platform**: Works on Windows, Linux, and Mac
- **Configurable**: YAML-based configuration with sensible defaults
- **Submission ready**: One-command ZIP preparation for hackathons

## Command-Line Interface

### Full Pipeline Runner

```bash
python run_pipeline.py --narrative NARRATIVE --backstory BACKSTORY [OPTIONS]

Required Arguments:
  --narrative PATH      Path to narrative text file
  --backstory PATH      Path to backstory text file

Optional Arguments:
  --config PATH         Configuration file (default: configs/config.yaml)
  --story-id ID         Story identifier (default: narrative filename)
  --output PATH         Binary prediction output file
  --csv PATH            CSV output (story_id, prediction, rationale)
  --detailed PATH       Detailed JSON output
  --verbose             Enable verbose logging
  --quiet               Suppress informational output

Examples:
  # Basic usage
  python run_pipeline.py --narrative story.txt --backstory backstory.txt
  
  # With CSV output for submission
  python run_pipeline.py --narrative story.txt --backstory backstory.txt --csv results.csv
  
  # Full outputs
  python run_pipeline.py --narrative story.txt --backstory backstory.txt \
      --output prediction.txt --csv results.csv --detailed details.json
```

### Output Files

- **Binary prediction** (`--output`): Single line with 0 or 1
- **CSV results** (`--csv`): `story_id,prediction,rationale` format
- **Detailed JSON** (`--detailed`): Complete analysis with all scores and evidence

## Project Structure

```
.
├── data/              # Data storage
├── ingestion/         # Data ingestion modules
├── retrieval/         # Document retrieval logic
├── reasoning/         # Classification reasoning
├── models/            # Model definitions and utilities
├── evaluation/        # Evaluation metrics and scripts
├── configs/           # Configuration files
└── requirements.txt   # Project dependencies
```

## Installation

```bash
pip install -r requirements.txt
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Pathway-based Narrative Ingestion

Ingest long-form narrative .txt files from a local folder using Pathway:

```python
from ingestion.pathway_ingest import ingest_narrative_folder
import pathway as pw

# Ingest all .txt files from data/narratives folder
narratives = ingest_narrative_folder(
    data_folder="data/narratives",
    output_file="data/ingested_narratives.jsonl"
)

# Run Pathway computation
pw.run()
```

### Batch Loading

For non-streaming batch processing:

```python
from ingestion.batch_loader import load_narratives_from_folder

# Load all narratives with full content (no truncation)
narratives = load_narratives_from_folder("data/narratives")

for narrative in narratives:
    print(f"Story ID: {narrative['story_id']}")
    print(f"Word Count: {narrative['word_count']}")
    print(f"Content: {narrative['content'][:100]}...")
```

### Semantic Chunking for Long Narratives

For 100k+ word narratives, use semantic chunking with paragraph preservation:

```python
from ingestion.chunker import SemanticChunker, get_chunking_stats

# Initialize chunker with sliding window and overlap
chunker = SemanticChunker(
    chunk_size=1000,         # 1000 words per chunk
    overlap=200,             # 200 word overlap
    preserve_paragraphs=True # Preserve paragraph boundaries
)

# Chunk a long narrative
chunks = chunker.chunk_narrative(
    text=long_narrative_text,
    story_id="story_001"
)

# Get statistics
stats = get_chunking_stats(chunks)
print(f"Created {stats['total_chunks']} chunks")
print(f"Average chunk size: {stats['avg_chunk_size']} words")
```

### Generate Embeddings

Generate embeddings for narrative chunks and backstory claims:

```python
from models.embedding_service import create_embedding_service

# Initialize embedding service
embedding_service = create_embedding_service(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    cache_embeddings=True
)

# Embed narrative chunks
embedded_chunks = embedding_service.embed_chunks(chunks)

# Embed backstory claims
backstory_claims = ["The hero trained at the Academy", "..."]
embedded_claims = embedding_service.embed_claims(backstory_claims)

# Similarity search
results = embedding_service.find_most_similar(
    query="What did the hero learn?",
    candidates=embedded_chunks,
    top_k=5
)
```

### Backstory Claim Decomposition

Decompose backstories into atomic claims:

```python
from reasoning.claim_decomposer import decompose_backstory, get_claim_summary

# Decompose backstory into structured claims
backstory = """
Aria was born in a small village. At age 12, she was sent to the Academy.
She believed she would become a great warrior. She wanted to unite the kingdoms.
"""

claims = decompose_backstory(backstory, story_id="aria")

# Claims are structured objects with type classification
for claim in claims:
    print(f"[{claim.claim_type}] {claim.text}")
    if claim.temporal_marker:
        print(f"  Temporal: {claim.temporal_marker}")

# Get summary statistics
summary = get_claim_summary(claims)
print(f"Total claims: {summary['total_claims']}")
print(f"By type: {summary['by_type']}")
```

**Claim Types:**
- **Events** - Things that happened (born, trained, discovered)
- **Beliefs** - What characters believe or think
- **Motivations** - Goals and desires (wanted to, hoped to)
- **Assumptions** - What characters assume or expect
- **Facts** - General factual statements

### Claim-Evidence Mapping

Map backstory claims to narrative chunks with relevance scores:

```python
from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from ingestion.chunker import SemanticChunker

# Decompose backstory into claims
claims = decompose_backstory(backstory_text, "aria")

# Chunk narrative
chunker = SemanticChunker(chunk_size=150, overlap=30)
chunks = chunker.chunk_narrative(narrative_text, "story")

# Map claims to evidence chunks
mapper = create_claim_evidence_mapping(
    claims=claims,
    chunks=chunks,
    top_k=5,
    relevance_threshold=0.3
)

# Get evidence for a specific claim
evidence = mapper.get_evidence_for_claim(claims[0].claim_id)
for e in evidence:
    print(f"Relevance: {e.relevance_score:.3f}")
    print(f"Chunk: {e.chunk_content}")

# Find chunks supporting multiple claims
shared = mapper.get_shared_evidence_chunks()

# Analyze claim support
from reasoning.claim_evidence_mapper import analyze_claim_support
analysis = analyze_claim_support(mapper, claims)
```

**Features:**
- One chunk can support multiple claims
- Each claim-evidence pair has relevance score
- Support/contradict classification
- Shared evidence tracking

### Consistency Evaluation

Evaluate whether chunks support, contradict, or constrain claims:

```python
from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_claims, get_consistency_summary
from ingestion.chunker import SemanticChunker

# Setup: decompose backstory and chunk narrative
claims = decompose_backstory(backstory_text, "aria")
chunker = SemanticChunker(chunk_size=150, overlap=30)
chunks = chunker.chunk_narrative(narrative_text, "story")

# Map claims to evidence
mapper = create_claim_evidence_mapping(claims, chunks)

# Evaluate consistency for all claims
evaluations = evaluate_all_claims(claims, mapper)

# View results
for claim_id, result in evaluations.items():
    print(f"Claim: {result['claim_text']}")
    print(f"Type: {result['consistency_type']}")  # support, contradict, neutral, constrain
    print(f"Score: {result['consistency_score']}")  # -1 to +1
    print(f"Confidence: {result['confidence']}")
    print(f"Reasoning: {result['reasoning']}")

# Get summary statistics
summary = get_consistency_summary(evaluations)
print(f"Supported: {summary['supported_claims']}")
print(f"Contradicted: {summary['contradicted_claims']}")
```

**Evaluation Features:**
- Rule-based heuristics (contradiction patterns, temporal consistency, entity matching)
- Consistency scoring from -1 (contradict) to +1 (support)
- Optional LLM-based scoring (extensible)
- Per-claim consistency scores with confidence
- Aggregated evaluations across multiple evidence chunks

### Global Binary Classification

Aggregate claim-level scores into single binary decision:

```python
from reasoning.global_consistency_classifier import (
    classify_global_consistency,
    get_binary_decision,
    explain_decision
)

# Get full decision with explanation
result = classify_global_consistency(claim_evaluations)

print(f"Decision: {result.is_consistent}")  # 1 = consistent, 0 = inconsistent
print(f"Confidence: {result.confidence}")
print(f"Global Score: {result.global_score}")
print(explain_decision(result))

# Or just get binary output
binary_decision = get_binary_decision(claim_evaluations)  # Returns 0 or 1
```

**Aggregation Features:**
- Strong contradictions override weak supports (3x weight by default)
- High-confidence contradictions have veto power
- Weighted scoring by claim type and confidence
- Configurable threshold and weights
- Detailed reasoning for decision

### Evidence Rationales

Generate concise, verbatim excerpts from narrative as evidence:

```python
from reasoning.evidence_rationale import (
    generate_evidence_rationales,
    format_rationales_report
)

# Generate rationales for all claims
rationales = generate_evidence_rationales(
    claims,
    claim_evaluations,
    max_excerpt_chars=200
)

# Access individual rationales
for claim_id, rationale in rationales.items():
    print(f"Type: {rationale.rationale_type}")  # 'support' or 'contradict'
    print(f"Excerpt: {rationale.excerpt}")      # Verbatim text (1-2 lines)
    print(f"Score: {rationale.consistency_score}")

# Generate formatted report
report = format_rationales_report(rationales)
print(report)
```

**Rationale Features:**
- Verbatim excerpts from narrative chunks
- Limited to 1-2 lines per claim
- Selects strongest supporting or contradicting evidence
- Sentence-aware extraction with keyword matching
- Configurable excerpt length (default 200 chars)

### CSV Results Generation

Generate results.csv for hackathon submission:

```python
from evaluation.csv_generator import generate_results_csv, validate_csv_format

# Generate CSV with required columns: story_id, prediction, rationale
generate_results_csv(
    story_id="story_001",
    prediction=1,  # 0 or 1
    rationales=rationales_dict,
    output_path="results.csv"
)

# Validate format
is_valid = validate_csv_format("results.csv")
```

**CSV Format:**
- **story_id**: Story identifier
- **prediction**: Binary decision (0 = inconsistent, 1 = consistent)
- **rationale**: Verbatim excerpt (1-2 lines) from narrative as evidence

**Features:**
- Automatic best rationale selection (contradicting for 0, supporting for 1)
- Batch processing support for multiple stories
- Format validation
- Incremental append mode

### Validation and Sanity Checks

Automatic validation of pipeline components:

```python
from evaluation.validation import PipelineValidator

# Validation runs automatically in run_pipeline.py
# Manual validation:
validator = PipelineValidator()
report = validator.run_full_validation(
    narrative_text, backstory_text, chunks, claims, evidence_mapper, global_result
)

print(f"Passed: {report['passed']}")
print(f"Warnings: {report['warnings']}")
print(f"Failed: {report['failed']}")
```

**Validation Checks:**
- **Long-context handling**: Verifies no truncation (≥95% coverage)
- **Chunk quality**: Validates chunk sizes and distribution
- **Retrieval coverage**: Ensures ≥80% of claims have evidence
- **Claim decomposition**: Validates claim extraction quality
- **Prediction stability**: Checks confidence levels (≥50%)
- **Consistency distribution**: Detects suspicious patterns

### Submission Preparation

Prepare codebase for ZIP submission:

```bash
# Create clean ZIP for submission
python prepare_submission.py

# Create submission directory without ZIP
python prepare_submission.py --no-zip

# Custom ZIP name
python prepare_submission.py --output my_submission.zip
```

**Submission includes:**
- All source code (cleaned)
- Requirements and configuration
- Documentation (README.md)
- Run scripts (run_pipeline.py, quick_start.py)

**Automatically excludes:**
- Virtual environments (.venv, venv)
- Cache files (__pycache__, *.pyc)
- IDE files (.vscode, .idea)
- Large data files
- Generated outputs

### Vector Store Retrieval

Retrieve narrative chunks given backstory claims:

```python
from retrieval.vector_store import create_vector_store
from ingestion.chunker import SemanticChunker

# Chunk narratives
chunker = SemanticChunker(chunk_size=1000, overlap=200)
chunks = chunker.chunk_narrative(narrative_text, "story_id")

# Create vector store
vector_store = create_vector_store(chunks)

# Retrieve top-k chunks for a backstory claim
claim = "The hero trained at the Academy of Light."
results = vector_store.retrieve_for_claim(
    claim=claim,
    top_k=5,
    similarity_threshold=0.3
)

# Results include similarity scores
for result in results:
    print(f"Score: {result['similarity_score']:.3f}")
    print(f"Content: {result['content']}")
```

### Pathway Vector Store

Create Pathway-compatible embeddings:

```python
from models.pathway_embeddings import create_embedded_chunks_pipeline
import pathway as pw

# Complete pipeline: ingest -> chunk -> embed
embedded_chunks = create_embedded_chunks_pipeline(
    data_folder="data/narratives",
    chunk_size=1000,
    overlap=200,
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    output_file="data/embedded_chunks.jsonl"
)

pw.run()
```

### Run Examples

## Running Examples

### Quick Start

```bash
# Run automated example with both consistent and inconsistent scenarios
python quick_start.py
```

### Individual Component Examples

```bash
# Ingestion example
python examples/ingest_example.py

# Chunking example (includes 100k+ word scenarios)
python examples/chunking_example.py

# Embedding generation example
python examples/embedding_example.py

# Vector store retrieval example
python examples/retrieval_example.py

# Claim decomposition example
python examples/claim_decomposition_example.py

# Claim-evidence mapping example
python examples/claim_evidence_example.py

# Consistency evaluation example
python examples/consistency_evaluation_example.py

# Global binary classification example
python examples/global_classification_example.py

# Evidence rationale generation example
python examples/evidence_rationale_example.py

# CSV results generation example
python examples/csv_generation_example.py
```
