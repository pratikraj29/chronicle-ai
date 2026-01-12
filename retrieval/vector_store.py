"""
Pathway-based vector store for long document retrieval.
Stores embedded narrative chunks and supports similarity-based retrieval.
"""

import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path

# Try to import Pathway, fall back if not available
try:
    import pathway as pw
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    pw = None

import numpy as np

from models.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class PathwayVectorStore:
    """
    Vector store for narrative chunks using Pathway framework.
    Supports similarity-based retrieval with scoring.
    """
    
    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        """
        Initialize the Pathway vector store.
        
        Args:
            embedding_service: Optional pre-initialized embedding service
            model_name: Model name if creating new embedding service
        """
        if not PATHWAY_AVAILABLE:
            raise ImportError(
                "Pathway is not available. Please install the real Pathway package "
                "or use SimpleVectorStore instead."
            )
        
        if embedding_service is None:
            from models.embedding_service import create_embedding_service
            self.embedding_service = create_embedding_service(model_name=model_name)
        else:
            self.embedding_service = embedding_service
        
        self.embedding_dim = self.embedding_service.get_embedding_dimension()
        self.chunks_table = None
        
        logger.info(f"PathwayVectorStore initialized (dim={self.embedding_dim})")
    
    def create_vector_index(
        self,
        chunks_table,
        embed_on_creation: bool = True
    ):
        """
        Create a vector index from chunks table.
        
        Args:
            chunks_table: Pathway table with chunks (must have 'content' field)
            embed_on_creation: Whether to generate embeddings immediately
            
        Returns:
            Indexed table with embeddings
        """
        if not PATHWAY_AVAILABLE:
            raise ImportError("Pathway is required for this operation")
        
        logger.info("Creating vector index from chunks table")
        
        if embed_on_creation:
            # Add embeddings using Pathway operations
            def generate_embedding(content: str) -> list:
                """Generate embedding for chunk content."""
                embedding = self.embedding_service.embed_text(content)
                return embedding.tolist()
            
            indexed_table = chunks_table.select(
                pw.this.chunk_id,
                pw.this.story_id,
                pw.this.chunk_index,
                pw.this.content,
                pw.this.word_count,
                embedding=pw.apply(generate_embedding, pw.this.content)
            )
        else:
            indexed_table = chunks_table
        
        self.chunks_table = indexed_table
        logger.info("Vector index created")
        
        return indexed_table
    
    def retrieve_similar_chunks(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        filter_story_id: Optional[str] = None
    ):
        """
        Retrieve top-k similar chunks for a query using Pathway.
        
        Args:
            query: Query text (e.g., backstory claim)
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score
            filter_story_id: Optional story ID to filter results
            
        Returns:
            Pathway table with similar chunks and scores
        """
        if not PATHWAY_AVAILABLE:
            raise ImportError("Pathway is required for this operation")
        
        if self.chunks_table is None:
            raise ValueError("Vector index not created. Call create_vector_index first.")
        
        logger.info(f"Retrieving top-{top_k} chunks for query (threshold={similarity_threshold})")
        
        # Generate query embedding
        query_embedding = self.embedding_service.embed_text(query)
        query_embedding_list = query_embedding.tolist()
        
        # Compute similarities in Pathway
        def compute_similarity(chunk_embedding: list) -> float:
            """Compute cosine similarity between query and chunk."""
            chunk_array = np.array(chunk_embedding)
            query_array = np.array(query_embedding_list)
            
            # Cosine similarity (both should be normalized)
            similarity = float(np.dot(query_array, chunk_array))
            return similarity
        
        # Add similarity scores
        with_scores = self.chunks_table.select(
            pw.this.chunk_id,
            pw.this.story_id,
            pw.this.chunk_index,
            pw.this.content,
            pw.this.word_count,
            pw.this.embedding,
            similarity_score=pw.apply(compute_similarity, pw.this.embedding)
        )
        
        # Filter by story if specified
        if filter_story_id:
            with_scores = with_scores.filter(pw.this.story_id == filter_story_id)
        
        # Filter by threshold
        if similarity_threshold > 0:
            with_scores = with_scores.filter(pw.this.similarity_score >= similarity_threshold)
        
        # Note: Pathway doesn't have built-in top-k sorting in streaming mode
        # For static mode, we can collect and sort
        # In production, you'd use pw.stdlib functions for this
        
        return with_scores


class VectorStoreRetriever:
    """
    High-level retriever for narrative chunks using vector similarity.
    Works with both Pathway and non-Pathway workflows.
    """
    
    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        """
        Initialize the vector store retriever.
        
        Args:
            embedding_service: Optional embedding service
            model_name: Model name if creating new service
        """
        if embedding_service is None:
            from models.embedding_service import create_embedding_service
            self.embedding_service = create_embedding_service(model_name=model_name)
        else:
            self.embedding_service = embedding_service
        
        self.chunks_store = []  # In-memory store for non-Pathway use
        logger.info("VectorStoreRetriever initialized")
    
    def index_chunks(self, chunks: List[Dict[str, any]]) -> None:
        """
        Index chunks in memory (non-Pathway).
        
        Args:
            chunks: List of chunk dictionaries
        """
        logger.info(f"Indexing {len(chunks)} chunks")
        
        # Ensure chunks have embeddings
        if not chunks or 'embedding' not in chunks[0]:
            chunks = self.embedding_service.embed_chunks(chunks)
        
        self.chunks_store = chunks
        logger.info(f"Indexed {len(self.chunks_store)} chunks")
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        filter_story_id: Optional[str] = None
    ) -> List[Dict[str, any]]:
        """
        Retrieve top-k similar chunks for a query.
        
        Args:
            query: Query text (backstory claim)
            top_k: Number of results to return
            similarity_threshold: Minimum similarity score
            filter_story_id: Optional story ID filter
            
        Returns:
            List of chunks with similarity scores
        """
        if not self.chunks_store:
            logger.warning("No chunks indexed")
            return []
        
        logger.info(f"Retrieving top-{top_k} chunks for query")
        
        # Filter by story if specified
        candidates = self.chunks_store
        if filter_story_id:
            candidates = [c for c in candidates if c.get('story_id') == filter_story_id]
        
        # Find similar chunks
        results = self.embedding_service.find_most_similar(
            query=query,
            candidates=candidates,
            top_k=top_k,
            similarity_threshold=similarity_threshold
        )
        
        logger.info(f"Retrieved {len(results)} chunks")
        return results
    
    def batch_retrieve(
        self,
        queries: List[str],
        top_k: int = 5,
        similarity_threshold: float = 0.0
    ) -> List[List[Dict[str, any]]]:
        """
        Retrieve similar chunks for multiple queries.
        
        Args:
            queries: List of query texts
            top_k: Number of results per query
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of result lists (one per query)
        """
        logger.info(f"Batch retrieval for {len(queries)} queries")
        
        all_results = []
        for query in queries:
            results = self.retrieve(
                query=query,
                top_k=top_k,
                similarity_threshold=similarity_threshold
            )
            all_results.append(results)
        
        return all_results
    
    def retrieve_for_claim(
        self,
        claim: str,
        top_k: int = 5,
        similarity_threshold: float = 0.3,
        return_scores: bool = True
    ) -> List[Dict[str, any]]:
        """
        Retrieve narrative chunks relevant to a backstory claim.
        
        Args:
            claim: Backstory claim text
            top_k: Number of chunks to retrieve
            similarity_threshold: Minimum similarity score
            return_scores: Whether to include similarity scores
            
        Returns:
            List of relevant chunks with scores
        """
        logger.info(f"Retrieving chunks for claim: {claim[:50]}...")
        
        results = self.retrieve(
            query=claim,
            top_k=top_k,
            similarity_threshold=similarity_threshold
        )
        
        if return_scores:
            # Scores already included by find_most_similar
            return results
        else:
            # Remove scores
            return [{k: v for k, v in r.items() if k != 'similarity_score'} 
                    for r in results]


def create_vector_store(
    chunks: List[Dict[str, any]],
    embedding_service: Optional[EmbeddingService] = None
) -> VectorStoreRetriever:
    """
    Factory function to create and populate a vector store.
    
    Args:
        chunks: List of chunk dictionaries
        embedding_service: Optional embedding service
        
    Returns:
        Initialized and populated VectorStoreRetriever
    """
    # Always use VectorStoreRetriever (works with and without Pathway)
    retriever = VectorStoreRetriever(embedding_service=embedding_service)
    retriever.index_chunks(chunks)
    return retriever


if PATHWAY_AVAILABLE:
    def create_pathway_vector_store(
        chunks_table,
        embedding_service: Optional[EmbeddingService] = None
    ) -> PathwayVectorStore:
        """
        Factory function to create a Pathway-based vector store.
        
        Args:
            chunks_table: Pathway table with chunks
            embedding_service: Optional embedding service
            
        Returns:
            Initialized PathwayVectorStore with indexed chunks
        """
        store = PathwayVectorStore(embedding_service=embedding_service)
        store.create_vector_index(chunks_table, embed_on_creation=True)
        return store
else:
    def create_pathway_vector_store(*args, **kwargs):
        """Pathway not available - use create_vector_store instead."""
        raise ImportError(
            "Pathway is not available. Use create_vector_store() with a list of chunks instead."
        )
