"""
Models module for embedding generation and vector operations.

Provides reusable embedding services for narrative chunks and backstory claims.
Includes Pathway integration for vector store compatibility.
"""

from .embedder import EmbeddingModel
from .embedding_service import EmbeddingService, create_embedding_service

# Try to import Pathway modules (may not be available on all platforms)
try:
    from .pathway_embeddings import (
        PathwayEmbeddingIntegration,
        embed_chunks_in_pathway,
        create_embedded_chunks_pipeline
    )
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    PathwayEmbeddingIntegration = None
    embed_chunks_in_pathway = None
    create_embedded_chunks_pipeline = None

__all__ = [
    'EmbeddingModel',
    'EmbeddingService',
    'create_embedding_service',
    'PATHWAY_AVAILABLE'
]

# Add Pathway exports if available
if PATHWAY_AVAILABLE:
    __all__.extend([
        'PathwayEmbeddingIntegration',
        'embed_chunks_in_pathway',
        'create_embedded_chunks_pipeline'
    ])

__all__ = [
    'EmbeddingModel',
    'EmbeddingService',
    'create_embedding_service',
    'PathwayEmbeddingIntegration',
    'embed_chunks_in_pathway',
    'create_embedded_chunks_pipeline'
]
