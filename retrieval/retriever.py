"""
Semantic retrieval for finding relevant backstory segments.
Enhanced with vector store capabilities.
"""

import logging
from typing import List, Dict, Optional

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from models.embedder import EmbeddingModel

logger = logging.getLogger(__name__)


class SemanticRetriever:
    """Retrieves relevant text segments using semantic similarity."""
    
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ):
        """
        Initialize the semantic retriever.
        
        Args:
            embedding_model: Embedding model for encoding texts
            top_k: Number of top segments to retrieve
            similarity_threshold: Minimum similarity score
        """
        self.embedding_model = embedding_model
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold
    
    def retrieve_relevant_context(
        self,
        query: str,
        context: str,
        chunk_size: int = 200,
        overlap: int = 50
    ) -> List[Dict[str, any]]:
        """
        Retrieve relevant context segments from backstory.
        
        Args:
            query: Query text (narrative)
            context: Context text (backstory)
            chunk_size: Size of text chunks in words
            overlap: Overlap between chunks in words
            
        Returns:
            List of relevant segments with scores
        """
        # Split context into chunks
        chunks = self._chunk_text(context, chunk_size, overlap)
        logger.info(f"Split context into {len(chunks)} chunks")
        
        if not chunks:
            return []
        
        # Encode query and chunks
        query_embedding = self.embedding_model.encode(query)
        chunk_embeddings = self.embedding_model.encode(chunks, show_progress=False)
        
        # Calculate similarities
        similarities = cosine_similarity(
            query_embedding.reshape(1, -1),
            chunk_embeddings
        )[0]
        
        # Get top-k relevant chunks
        relevant_indices = np.argsort(similarities)[::-1][:self.top_k]
        
        # Filter by threshold and prepare results
        relevant_segments = []
        for idx in relevant_indices:
            score = float(similarities[idx])
            if score >= self.similarity_threshold:
                relevant_segments.append({
                    'text': chunks[idx],
                    'score': score,
                    'index': int(idx)
                })
        
        logger.info(f"Retrieved {len(relevant_segments)} relevant segments (threshold: {self.similarity_threshold})")
        return relevant_segments
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Size of chunks in words
            overlap: Overlap between chunks in words
            
        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        
        step = chunk_size - overlap
        for i in range(0, len(words), step):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def retrieve_from_chunks(
        self,
        query: str,
        chunks: List[Dict[str, any]],
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None
    ) -> List[Dict[str, any]]:
        """
        Retrieve relevant chunks from pre-chunked narratives.
        
        Args:
            query: Query text
            chunks: List of chunk dictionaries with 'content' field
            top_k: Number of results (uses self.top_k if None)
            similarity_threshold: Minimum score (uses self.similarity_threshold if None)
            
        Returns:
            List of relevant chunks with similarity scores
        """
        top_k = top_k or self.top_k
        similarity_threshold = similarity_threshold or self.similarity_threshold
        
        if not chunks:
            return []
        
        # Extract chunk contents
        chunk_texts = [chunk.get('content', '') for chunk in chunks]
        
        # Encode query and chunks
        query_embedding = self.embedding_model.encode(query)
        chunk_embeddings = self.embedding_model.encode(chunk_texts, show_progress=False)
        
        # Calculate similarities
        similarities = cosine_similarity(
            query_embedding.reshape(1, -1),
            chunk_embeddings
        )[0]
        
        # Get top-k
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Prepare results with scores
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score >= similarity_threshold:
                result = chunks[idx].copy()
                result['similarity_score'] = score
                result['rank'] = len(results) + 1
                results.append(result)
        
        logger.info(f"Retrieved {len(results)} chunks (threshold={similarity_threshold})")
        return results
