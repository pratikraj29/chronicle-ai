"""
Embedding model wrapper for text encoding.
Provides reusable embedding service for narrative chunks and backstory claims.
"""

import logging
from typing import List, Union, Dict, Optional
from pathlib import Path

import torch
from sentence_transformers import SentenceTransformer
import numpy as np
import pickle

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Wrapper for sentence transformer embedding models."""
    
    def __init__(self, model_name: str, max_length: int = 512, cache_dir: Optional[str] = None):
        """
        Initialize the embedding model.
        
        Args:
            model_name: Name of the sentence transformer model
            max_length: Maximum sequence length
            cache_dir: Optional directory to cache model files
        """
        self.model_name = model_name
        self.max_length = max_length
        self.cache_dir = cache_dir
        
        logger.info(f"Loading embedding model: {model_name}")
        
        # Load model with optional cache
        if cache_dir:
            Path(cache_dir).mkdir(parents=True, exist_ok=True)
            self.model = SentenceTransformer(model_name, cache_folder=cache_dir)
        else:
            self.model = SentenceTransformer(model_name)
        
        self.model.max_seq_length = max_length
        
        # Set device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        logger.info(f"Model loaded on device: {self.device}")
        logger.info(f"Embedding dimension: {self.get_embedding_dimension()}")
    
    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        show_progress: bool = False,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Encode text(s) into embeddings.
        
        Args:
            texts: Single text or list of texts
            batch_size: Batch size for encoding
            show_progress: Whether to show progress bar
            normalize: Whether to L2-normalize embeddings
            
        Returns:
            Numpy array of embeddings
        """
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=normalize
        )
        
        return embeddings
    
    def encode_single(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Encode a single text into embedding.
        
        Args:
            text: Text to encode
            normalize: Whether to L2-normalize
            
        Returns:
            1D numpy array embedding
        """
        embedding = self.encode(text, batch_size=1, normalize=normalize)
        return embedding[0]
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings."""
        return self.model.get_sentence_embedding_dimension()
    
    def similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score between -1 and 1
        """
        embeddings = self.encode([text1, text2], normalize=True)
        similarity = np.dot(embeddings[0], embeddings[1])
        return float(similarity)
