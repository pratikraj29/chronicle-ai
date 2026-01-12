"""
Data ingestion module for narrative text files.

Supports both Pathway-based streaming ingestion and batch loading.
All ingestion methods preserve full document content without truncation.
Includes semantic chunking for long-form narratives (100k+ words).
"""

from .data_loader import load_text_data

# Try to import Pathway modules (may not be available on all platforms)
try:
    from .pathway_ingest import (
        NarrativeIngestion,
        create_narrative_pipeline,
        ingest_narrative_folder
    )
    from .pathway_chunking import (
        create_chunking_pipeline,
        ingest_and_chunk_narratives
    )
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    NarrativeIngestion = None
    create_narrative_pipeline = None
    ingest_narrative_folder = None
    create_chunking_pipeline = None
    ingest_and_chunk_narratives = None

from .batch_loader import (
    BatchNarrativeLoader,
    load_narratives_from_folder
)
from .chunker import (
    SemanticChunker,
    chunk_long_narrative,
    get_chunking_stats
)

__all__ = [
    'load_text_data',
    'BatchNarrativeLoader',
    'load_narratives_from_folder',
    'SemanticChunker',
    'chunk_long_narrative',
    'get_chunking_stats',
    'PATHWAY_AVAILABLE'
]

# Add Pathway exports if available
if PATHWAY_AVAILABLE:
    __all__.extend([
        'NarrativeIngestion',
        'create_narrative_pipeline',
        'ingest_narrative_folder',
        'create_chunking_pipeline',
        'ingest_and_chunk_narratives'
    ])

__all__ = [
    'load_text_data',
    'NarrativeIngestion',
    'create_narrative_pipeline',
    'ingest_narrative_folder',
    'BatchNarrativeLoader',
    'load_narratives_from_folder',
    'SemanticChunker',
    'chunk_long_narrative',
    'get_chunking_stats',
    'create_chunking_pipeline',
    'ingest_and_chunk_narratives'
]
