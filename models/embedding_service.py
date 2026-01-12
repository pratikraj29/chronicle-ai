"""
Reusable embedding service for narrative chunks and backstory claims.
Provides high-level API for embedding generation with caching and batch processing.
"""

import logging
from typing import List, Dict, Optional, Union
from pathlib import Path
import pickle
import hashlib

import numpy as np
from tqdm import tqdm

from models.embedder import EmbeddingModel

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    High-level service for generating and managing embeddings.
    Supports narrative chunks, backstory claims, and caching.
    """
    
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        max_length: int = 512,
        cache_embeddings: bool = True,
        cache_dir: str = "data/embeddings_cache"
    ):
        """
        Initialize the embedding service.
        
        Args:
            model_name: Name of sentence transformer model
            max_length: Maximum sequence length
            cache_embeddings: Whether to cache computed embeddings
            cache_dir: Directory for caching embeddings
        """
        self.model_name = model_name
        self.cache_embeddings = cache_embeddings
        self.cache_dir = Path(cache_dir)
        
        if cache_embeddings:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize embedding model
        self.embedder = EmbeddingModel(
            model_name=model_name,
            max_length=max_length
        )
        
        self.embedding_dim = self.embedder.get_embedding_dimension()
        logger.info(f"EmbeddingService initialized with {model_name} (dim={self.embedding_dim})")
    
    def embed_chunks(
        self,
        chunks: List[Dict[str, any]],
        text_field: str = "content",
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[Dict[str, any]]:
        """
        Generate embeddings for narrative chunks.
        
        Args:
            chunks: List of chunk dictionaries
            text_field: Field name containing text to embed
            batch_size: Batch size for encoding
            show_progress: Show progress bar
            
        Returns:
            Chunks with added 'embedding' field
        """
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        
        # Extract texts
        texts = [chunk[text_field] for chunk in chunks]
        
        # Check cache
        if self.cache_embeddings:
            cached_embeddings = self._load_cached_embeddings(texts, "chunks")
            if cached_embeddings is not None:
                logger.info("Loaded embeddings from cache")
                for chunk, embedding in zip(chunks, cached_embeddings):
                    chunk['embedding'] = embedding
                return chunks
        
        # Generate embeddings
        embeddings = self.embedder.encode(
            texts,
            batch_size=batch_size,
            show_progress=show_progress,
            normalize=True
        )
        
        # Add embeddings to chunks
        for chunk, embedding in zip(chunks, embeddings):
            chunk['embedding'] = embedding
            chunk['embedding_dim'] = len(embedding)
            chunk['embedding_model'] = self.model_name
        
        # Cache embeddings
        if self.cache_embeddings:
            self._save_cached_embeddings(texts, embeddings, "chunks")
        
        logger.info(f"Generated embeddings with dimension {self.embedding_dim}")
        return chunks
    
    def embed_claims(
        self,
        claims: List[Union[str, Dict[str, any]]],
        text_field: str = "claim",
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[Dict[str, any]]:
        """
        Generate embeddings for backstory claims.
        
        Args:
            claims: List of claim strings or dictionaries
            text_field: Field name if claims are dicts
            batch_size: Batch size for encoding
            show_progress: Show progress bar
            
        Returns:
            List of claim dictionaries with embeddings
        """
        # Normalize to list of dicts
        claim_dicts = []
        texts = []
        
        for i, claim in enumerate(claims):
            if isinstance(claim, str):
                claim_dict = {
                    'claim_id': f"claim_{i}",
                    text_field: claim
                }
            else:
                claim_dict = claim.copy()
                if 'claim_id' not in claim_dict:
                    claim_dict['claim_id'] = f"claim_{i}"
            
            claim_dicts.append(claim_dict)
            texts.append(claim_dict[text_field])
        
        logger.info(f"Generating embeddings for {len(claim_dicts)} claims")
        
        # Check cache
        if self.cache_embeddings:
            cached_embeddings = self._load_cached_embeddings(texts, "claims")
            if cached_embeddings is not None:
                logger.info("Loaded embeddings from cache")
                for claim_dict, embedding in zip(claim_dicts, cached_embeddings):
                    claim_dict['embedding'] = embedding
                return claim_dicts
        
        # Generate embeddings
        embeddings = self.embedder.encode(
            texts,
            batch_size=batch_size,
            show_progress=show_progress,
            normalize=True
        )
        
        # Add embeddings to claims
        for claim_dict, embedding in zip(claim_dicts, embeddings):
            claim_dict['embedding'] = embedding
            claim_dict['embedding_dim'] = len(embedding)
            claim_dict['embedding_model'] = self.model_name
        
        # Cache embeddings
        if self.cache_embeddings:
            self._save_cached_embeddings(texts, embeddings, "claims")
        
        logger.info(f"Generated embeddings for claims with dimension {self.embedding_dim}")
        return claim_dicts
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            1D numpy array embedding
        """
        return self.embedder.encode_single(text, normalize=True)
    
    def compute_similarities(
        self,
        query_embedding: np.ndarray,
        embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Compute cosine similarities between query and multiple embeddings.
        
        Args:
            query_embedding: Query embedding (1D array)
            embeddings: Matrix of embeddings (2D array)
            
        Returns:
            Array of similarity scores
        """
        # Ensure normalized
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
        embeddings_norm = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-8)
        
        similarities = np.dot(embeddings_norm, query_norm)
        return similarities
    
    def find_most_similar(
        self,
        query: str,
        candidates: List[Dict[str, any]],
        top_k: int = 5,
        similarity_threshold: float = 0.0
    ) -> List[Dict[str, any]]:
        """
        Find most similar candidates to a query.
        
        Args:
            query: Query text
            candidates: List of candidates with 'embedding' field
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of candidates with similarity scores
        """
        # Generate query embedding
        query_embedding = self.embed_text(query)
        
        # Extract candidate embeddings
        candidate_embeddings = np.array([c['embedding'] for c in candidates])
        
        # Compute similarities
        similarities = self.compute_similarities(query_embedding, candidate_embeddings)
        
        # Get top-k
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Filter and prepare results
        results = []
        for idx in top_indices:
            similarity = float(similarities[idx])
            if similarity >= similarity_threshold:
                result = candidates[idx].copy()
                result['similarity_score'] = similarity
                results.append(result)
        
        logger.debug(f"Found {len(results)} similar items (threshold={similarity_threshold})")
        return results
    
    def _get_cache_key(self, texts: List[str], prefix: str) -> str:
        """Generate cache key from texts."""
        combined = "|".join(texts)
        hash_obj = hashlib.md5(combined.encode())
        return f"{prefix}_{hash_obj.hexdigest()}.pkl"
    
    def _load_cached_embeddings(
        self,
        texts: List[str],
        prefix: str
    ) -> Optional[np.ndarray]:
        """Load embeddings from cache if available."""
        cache_key = self._get_cache_key(texts, prefix)
        cache_path = self.cache_dir / cache_key
        
        if cache_path.exists():
            try:
                with open(cache_path, 'rb') as f:
                    cached_data = pickle.load(f)
                
                # Verify model matches
                if cached_data.get('model_name') == self.model_name:
                    return cached_data['embeddings']
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
        
        return None
    
    def _save_cached_embeddings(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        prefix: str
    ) -> None:
        """Save embeddings to cache."""
        cache_key = self._get_cache_key(texts, prefix)
        cache_path = self.cache_dir / cache_key
        
        try:
            cached_data = {
                'model_name': self.model_name,
                'embeddings': embeddings,
                'num_texts': len(texts)
            }
            
            with open(cache_path, 'wb') as f:
                pickle.dump(cached_data, f)
            
            logger.debug(f"Saved embeddings to cache: {cache_key}")
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")
    
    def get_embedding_dimension(self) -> int:
        """Get embedding dimension."""
        return self.embedding_dim


def create_embedding_service(
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    cache_embeddings: bool = True
) -> EmbeddingService:
    """
    Factory function to create an embedding service.
    
    Args:
        model_name: Name of sentence transformer model
        cache_embeddings: Whether to cache embeddings
        
    Returns:
        Initialized EmbeddingService
    """
    return EmbeddingService(
        model_name=model_name,
        cache_embeddings=cache_embeddings
    )
