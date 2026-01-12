"""
Pathway integration for embedding generation and vector storage.
Creates Pathway-compatible embeddings for vector similarity search.
"""

import logging
from typing import Optional, List

# Try to import Pathway
try:
    import pathway as pw
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    pw = None

import numpy as np

from models.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class PathwayEmbeddingIntegration:
    """
    Integrates embedding service with Pathway for vector operations.
    Ensures embeddings are compatible with Pathway vector store.
    """
    
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        max_length: int = 512
    ):
        """
        Initialize Pathway embedding integration.
        
        Args:
            model_name: Sentence transformer model name
            max_length: Maximum sequence length
        """
        self.embedding_service = EmbeddingService(
            model_name=model_name,
            max_length=max_length,
            cache_embeddings=True
        )
        self.embedding_dim = self.embedding_service.get_embedding_dimension()
        logger.info(f"PathwayEmbeddingIntegration initialized (dim={self.embedding_dim})")
    
    def embed_chunks_for_pathway(
        self,
        chunks_table: pw.Table
    ) -> pw.Table:
        """
        Add embeddings to a Pathway table of chunks.
        
        Args:
            chunks_table: Pathway table with 'content' field
            
        Returns:
            Table with added 'embedding' field
        """
        logger.info("Adding embeddings to Pathway chunks table")
        
        # Define embedding function for Pathway
        def generate_embedding(content: str) -> list:
            """Generate embedding for content."""
            embedding = self.embedding_service.embed_text(content)
            # Convert to list for Pathway compatibility
            return embedding.tolist()
        
        # Apply embedding to each row
        enriched_table = chunks_table.select(
            pw.this.chunk_id,
            pw.this.story_id,
            pw.this.chunk_index,
            pw.this.content,
            pw.this.word_count,
            embedding=pw.apply(generate_embedding, pw.this.content)
        )
        
        logger.info("Embeddings added to Pathway table")
        return enriched_table
    
    def create_vector_index(
        self,
        embeddings_table: pw.Table,
        index_type: str = "brute_force"
    ) -> pw.Table:
        """
        Create a vector index for similarity search in Pathway.
        
        Args:
            embeddings_table: Table with embeddings
            index_type: Type of index ('brute_force', 'approximate')
            
        Returns:
            Indexed table for fast similarity search
        """
        logger.info(f"Creating vector index (type={index_type})")
        
        # For now, return the table as-is
        # Pathway will handle vector operations natively
        # In production, you might use pw.stdlib.indexing or similar
        
        return embeddings_table
    
    def similarity_search(
        self,
        query_embedding: List[float],
        embeddings_table: pw.Table,
        top_k: int = 5
    ) -> pw.Table:
        """
        Perform similarity search in Pathway table.
        
        Args:
            query_embedding: Query embedding as list
            embeddings_table: Table with embeddings
            top_k: Number of results to return
            
        Returns:
            Table with top-k similar items
        """
        query_array = np.array(query_embedding)
        
        # Define similarity computation
        def compute_similarity(candidate_embedding: list) -> float:
            """Compute cosine similarity."""
            candidate_array = np.array(candidate_embedding)
            # Cosine similarity
            similarity = np.dot(query_array, candidate_array) / (
                np.linalg.norm(query_array) * np.linalg.norm(candidate_array) + 1e-8
            )
            return float(similarity)
        
        # Add similarity scores
        with_scores = embeddings_table.select(
            pw.this.chunk_id,
            pw.this.story_id,
            pw.this.content,
            pw.this.embedding,
            similarity_score=pw.apply(compute_similarity, pw.this.embedding)
        )
        
        # Note: Pathway doesn't have direct top-k in the same way
        # This is a simplified version
        return with_scores


def embed_chunks_in_pathway(
    chunks_table: pw.Table,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
) -> pw.Table:
    """
    Convenience function to embed chunks in a Pathway pipeline.
    
    Args:
        chunks_table: Pathway table with chunks
        model_name: Sentence transformer model name
        
    Returns:
        Table with embeddings
    """
    integration = PathwayEmbeddingIntegration(model_name=model_name)
    return integration.embed_chunks_for_pathway(chunks_table)


def create_embedded_chunks_pipeline(
    data_folder: str = "data/narratives",
    chunk_size: int = 1000,
    overlap: int = 200,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    output_file: Optional[str] = None
) -> pw.Table:
    """
    Complete pipeline: ingest -> chunk -> embed.
    
    Args:
        data_folder: Path to narrative files
        chunk_size: Chunk size in words
        overlap: Overlap in words
        model_name: Embedding model name
        output_file: Optional output file
        
    Returns:
        Pathway table with embedded chunks
    """
    from ingestion.pathway_chunking import ingest_and_chunk_narratives
    
    logger.info("Creating complete embedded chunks pipeline")
    
    # Step 1: Ingest and chunk
    chunks_table = ingest_and_chunk_narratives(
        data_folder=data_folder,
        chunk_size=chunk_size,
        overlap=overlap,
        preserve_paragraphs=True,
        output_file=None
    )
    
    # Step 2: Add embeddings
    embedded_chunks = embed_chunks_in_pathway(chunks_table, model_name)
    
    # Step 3: Write output if specified
    if output_file:
        # Note: Writing embeddings to CSV may not work well due to array format
        # Use JSON for better compatibility
        if output_file.endswith('.jsonl') or output_file.endswith('.json'):
            pw.io.jsonlines.write(embedded_chunks, output_file)
            logger.info(f"Embedded chunks will be written to {output_file}")
    
    logger.info("Embedded chunks pipeline created")
    return embedded_chunks
