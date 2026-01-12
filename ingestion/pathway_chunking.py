"""
Pathway integration for semantic chunking pipeline.
Processes ingested narratives and chunks them for downstream tasks.
"""

import logging
from typing import Optional

# Try to import Pathway
try:
    import pathway as pw
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    pw = None

from ingestion.chunker import SemanticChunker

logger = logging.getLogger(__name__)


def create_chunking_pipeline(
    narratives_table,
    chunk_size: int = 1000,
    overlap: int = 200,
    preserve_paragraphs: bool = True
):
    """
    Create a Pathway pipeline that chunks narratives.
    
    Args:
        narratives_table: Input table with narratives (must have 'content' and 'story_id')
        chunk_size: Target chunk size in words
        overlap: Overlap between chunks in words
        preserve_paragraphs: Whether to preserve paragraph boundaries
        
    Returns:
        Pathway table with chunks
    """
    logger.info(
        f"Creating chunking pipeline: chunk_size={chunk_size}, "
        f"overlap={overlap}, preserve_paragraphs={preserve_paragraphs}"
    )
    
    # Initialize chunker
    chunker = SemanticChunker(
        chunk_size=chunk_size,
        overlap=overlap,
        preserve_paragraphs=preserve_paragraphs
    )
    
    # Define chunking function for Pathway
    def chunk_narrative_pw(content: str, story_id: str) -> list:
        """Chunk a single narrative for Pathway processing."""
        chunks = chunker.chunk_narrative(content, story_id)
        return chunks
    
    # Apply chunking to each narrative
    # Note: This uses pw.apply_with_type to handle list outputs
    chunks_table = narratives_table.select(
        chunks=pw.apply(
            chunk_narrative_pw,
            pw.this.content,
            pw.this.story_id
        )
    )
    
    # Flatten the list of chunks into individual rows
    chunks_table = chunks_table.flatten(pw.this.chunks)
    
    # Extract chunk fields
    chunks_table = chunks_table.select(
        chunk_id=pw.this.chunks['chunk_id'],
        story_id=pw.this.chunks['story_id'],
        chunk_index=pw.this.chunks['chunk_index'],
        content=pw.this.chunks['content'],
        word_count=pw.this.chunks['word_count'],
        char_count=pw.this.chunks['char_count'],
        has_overlap=pw.this.chunks['has_overlap'],
        overlap_words=pw.this.chunks['overlap_words']
    )
    
    logger.info("Chunking pipeline created successfully")
    return chunks_table


def ingest_and_chunk_narratives(
    data_folder: str = "data/narratives",
    chunk_size: int = 1000,
    overlap: int = 200,
    preserve_paragraphs: bool = True,
    output_file: Optional[str] = None
) -> pw.Table:
    """
    Complete pipeline: ingest narratives and chunk them.
    
    Args:
        data_folder: Path to folder with narrative files
        chunk_size: Target chunk size in words
        overlap: Overlap between chunks
        preserve_paragraphs: Preserve paragraph boundaries
        output_file: Optional output file for chunks
        
    Returns:
        Pathway table with chunks
    """
    from ingestion.pathway_ingest import create_narrative_pipeline
    
    logger.info("Starting ingest and chunk pipeline")
    
    # Step 1: Ingest narratives
    narratives = create_narrative_pipeline(data_folder, streaming=False)
    
    # Step 2: Chunk narratives
    chunks = create_chunking_pipeline(
        narratives,
        chunk_size=chunk_size,
        overlap=overlap,
        preserve_paragraphs=preserve_paragraphs
    )
    
    # Step 3: Write output if specified
    if output_file:
        if output_file.endswith('.csv'):
            pw.io.csv.write(chunks, output_file)
        elif output_file.endswith('.jsonl') or output_file.endswith('.json'):
            pw.io.jsonlines.write(chunks, output_file)
        
        logger.info(f"Chunks will be written to {output_file}")
    
    return chunks
