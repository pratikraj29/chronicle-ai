"""
Document retrieval module for narrative chunks.

Supports semantic retrieval and vector store operations.
Includes Pathway-based vector store for long document retrieval.
"""

import logging

from .retriever import SemanticRetriever

# Try to import Pathway-dependent modules
try:
    from .vector_store import (
        VectorStoreRetriever,
        PathwayVectorStore,
        create_vector_store,
        create_pathway_vector_store,
        PATHWAY_AVAILABLE as _PATHWAY_CHECK
    )
    if not _PATHWAY_CHECK:
        # vector_store module loaded but Pathway not available inside it
        raise ImportError("Pathway not available in vector_store")
    PATHWAY_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("Pathway vector store available")
except (ImportError, AttributeError) as e:
    # Fall back to simple vector store
    logger = logging.getLogger(__name__)
    logger.warning(f"Pathway not available, using simple vector store: {e}")
    
    from .simple_vector_store import (
        VectorStoreRetriever,
        SimpleVectorStore as PathwayVectorStore,
        create_vector_store
    )
    
    def create_pathway_vector_store(*args, **kwargs):
        """Pathway not available."""
        raise ImportError("Pathway is not available. Use create_vector_store() instead.")
    
    PATHWAY_AVAILABLE = False

__all__ = [
    'SemanticRetriever',
    'VectorStoreRetriever',
    'PathwayVectorStore',
    'create_vector_store',
    'PATHWAY_AVAILABLE'
]

if create_pathway_vector_store:
    __all__.append('create_pathway_vector_store')
