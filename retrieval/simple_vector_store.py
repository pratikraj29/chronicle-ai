"""
Simple vector store implementation without Pathway dependency.
Used when Pathway is not available.
"""

import logging
from typing import List, Dict, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from models.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class SimpleVectorStore:
    """
    Simple vector store for narrative chunks using in-memory storage.
    Provides basic similarity-based retrieval without Pathway.
    """
    
    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        """Initialize the simple vector store."""
        if embedding_service is None:
            from models.embedding_service import create_embedding_service
            self.embedding_service = create_embedding_service(model_name=model_name)
        else:
            self.embedding_service = embedding_service
        
        self.chunks = []
        self.embeddings = []
        
        logger.info("SimpleVectorStore initialized (in-memory mode)")
    
    def add_chunks(self, chunks: List[Dict]) -> None:
        """
        Add chunks to the vector store.
        
        Args:
            chunks: List of chunk dictionaries with 'content' field
        """
        self.chunks = chunks
        
        # Generate embeddings
        texts = [chunk['content'] for chunk in chunks]
        self.embeddings = self.embedding_service.embed_texts(texts)
        
        logger.info(f"Added {len(chunks)} chunks to vector store")
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.0
    ) -> List[Dict]:
        """
        Retrieve top-k similar chunks for a query.
        
        Args:
            query: Query text
            top_k: Number of results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of chunks with similarity scores
        """
        if not self.chunks:
            return []
        
        # Embed query
        query_embedding = self.embedding_service.embed_texts([query])[0]
        
        # Compute similarities
        similarities = cosine_similarity(
            [query_embedding],
            self.embeddings
        )[0]
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Filter by threshold and create results
        results = []
        for idx in top_indices:
            score = similarities[idx]
            if score >= threshold:
                result = self.chunks[idx].copy()
                result['similarity_score'] = float(score)
                results.append(result)
        
        return results


class VectorStoreRetriever:
    """
    Retriever interface that works with simple vector store.
    Compatible API with Pathway version.
    """
    
    def __init__(
        self,
        chunks: List[Dict],
        embedding_service: Optional[EmbeddingService] = None
    ):
        """Initialize retriever with chunks."""
        self.vector_store = SimpleVectorStore(embedding_service=embedding_service)
        self.vector_store.add_chunks(chunks)
    
    def retrieve_for_claim(
        self,
        claim: str,
        top_k: int = 5,
        similarity_threshold: float = 0.3
    ) -> List[Dict]:
        """
        Retrieve relevant chunks for a claim.
        
        Args:
            claim: Claim text
            top_k: Number of results
            similarity_threshold: Minimum similarity
            
        Returns:
            List of relevant chunks with scores
        """
        return self.vector_store.retrieve(
            query=claim,
            top_k=top_k,
            threshold=similarity_threshold
        )


def create_vector_store(chunks: List[Dict], **kwargs) -> VectorStoreRetriever:
    """
    Create a vector store from chunks (simplified version).
    
    Args:
        chunks: List of chunk dictionaries
        **kwargs: Additional arguments (ignored for compatibility)
        
    Returns:
        VectorStoreRetriever instance
    """
    return VectorStoreRetriever(chunks)
