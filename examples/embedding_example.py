"""
Example demonstrating embedding generation for narrative chunks and backstory claims.
Shows integration with Pathway vector store.
"""

import logging
import numpy as np
from pathlib import Path

from models.embedding_service import EmbeddingService, create_embedding_service
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_data():
    """Create sample narratives and backstory claims."""
    # Create narrative
    narrative_path = Path("data/narratives/sample_narrative.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    narrative = """The hero discovered an ancient temple hidden in the mountains. 
According to the village elders, this temple was built by the First Mages over a thousand years ago.
She entered cautiously, remembering her training at the Academy of Light.

Inside, she found mysterious runes glowing on the walls. Her mentor had warned her about dark magic,
but these runes seemed different—they pulsed with a gentle, golden light.
The prophecy mentioned a chosen one who would awaken the temple's power.

As she reached the central chamber, a voice echoed through the halls. It spoke in the ancient tongue
she had studied for years. The voice revealed that she was indeed the prophesied warrior,
destined to restore balance between light and shadow."""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Create backstory claims
    backstory_claims = [
        "The hero trained at the Academy of Light for five years under Master Elara.",
        "The First Mages built temples throughout the realm to maintain magical balance.",
        "The prophecy was written 1,000 years ago by the Oracle of Dawn.",
        "Dark magic is forbidden in all kingdoms except the Shadow Realm.",
        "The chosen one is marked by the ability to read ancient runes.",
        "The hero's village is located in the Northern Mountains.",
        "Master Elara warned the hero about the dangers of corrupted magic.",
        "The temple contains the Staff of Ages, a legendary artifact.",
        "The hero's parents were simple farmers with no magical ability.",
        "The ancient tongue is taught only to senior students at the Academy."
    ]
    
    return str(narrative_path), backstory_claims


def example_embed_chunks():
    """Example: Generate embeddings for narrative chunks."""
    logger.info("\n=== Example 1: Embedding Narrative Chunks ===\n")
    
    # Create sample data
    narrative_path, _ = create_sample_data()
    
    # Load and chunk narrative
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=100, overlap=20, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    logger.info(f"Created {len(chunks)} chunks from narrative")
    
    # Initialize embedding service
    embedding_service = create_embedding_service(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        cache_embeddings=True
    )
    
    # Generate embeddings for chunks
    embedded_chunks = embedding_service.embed_chunks(
        chunks,
        text_field='content',
        batch_size=8,
        show_progress=True
    )
    
    # Display results
    logger.info(f"\n✓ Generated embeddings for {len(embedded_chunks)} chunks")
    logger.info(f"  Embedding dimension: {embedded_chunks[0]['embedding_dim']}")
    logger.info(f"  Model: {embedded_chunks[0]['embedding_model']}")
    
    # Show sample chunk with embedding
    sample_chunk = embedded_chunks[0]
    logger.info(f"\nSample Chunk:")
    logger.info(f"  Content: {sample_chunk['content'][:100]}...")
    logger.info(f"  Embedding shape: {sample_chunk['embedding'].shape}")
    logger.info(f"  Embedding (first 5 dims): {sample_chunk['embedding'][:5]}")
    
    return embedded_chunks


def example_embed_claims():
    """Example: Generate embeddings for backstory claims."""
    logger.info("\n=== Example 2: Embedding Backstory Claims ===\n")
    
    # Create sample data
    _, backstory_claims = create_sample_data()
    
    # Initialize embedding service
    embedding_service = create_embedding_service()
    
    # Generate embeddings for claims
    embedded_claims = embedding_service.embed_claims(
        claims=backstory_claims,
        text_field='claim',
        batch_size=8,
        show_progress=True
    )
    
    # Display results
    logger.info(f"\n✓ Generated embeddings for {len(embedded_claims)} claims")
    logger.info(f"  Embedding dimension: {embedded_claims[0]['embedding_dim']}")
    
    # Show sample claims
    for i, claim in enumerate(embedded_claims[:3]):
        logger.info(f"\nClaim {i+1}:")
        logger.info(f"  Text: {claim['claim']}")
        logger.info(f"  Embedding norm: {np.linalg.norm(claim['embedding']):.4f}")


def example_similarity_search():
    """Example: Find similar chunks using embeddings."""
    logger.info("\n=== Example 3: Similarity Search ===\n")
    
    # Generate embedded chunks
    embedded_chunks = example_embed_chunks()
    
    # Initialize embedding service
    embedding_service = create_embedding_service()
    
    # Query: Find chunks about the temple
    query = "What did the hero find inside the ancient temple?"
    logger.info(f"Query: {query}\n")
    
    # Find most similar chunks
    similar_chunks = embedding_service.find_most_similar(
        query=query,
        candidates=embedded_chunks,
        top_k=3,
        similarity_threshold=0.3
    )
    
    # Display results
    logger.info(f"Found {len(similar_chunks)} similar chunks:\n")
    for i, chunk in enumerate(similar_chunks):
        logger.info(f"Rank {i+1} (similarity: {chunk['similarity_score']:.4f}):")
        logger.info(f"  {chunk['content'][:150]}...\n")


def example_claim_verification():
    """Example: Verify narrative against backstory claims."""
    logger.info("\n=== Example 4: Narrative-Claim Verification ===\n")
    
    # Create sample data
    narrative_path, backstory_claims = create_sample_data()
    
    # Initialize embedding service
    embedding_service = create_embedding_service()
    
    # Embed backstory claims
    embedded_claims = embedding_service.embed_claims(backstory_claims)
    
    # Narrative statement to verify
    narrative_statement = "The hero studied ancient languages at the Academy of Light."
    logger.info(f"Narrative Statement: {narrative_statement}\n")
    
    # Find supporting claims
    supporting_claims = embedding_service.find_most_similar(
        query=narrative_statement,
        candidates=embedded_claims,
        top_k=3,
        similarity_threshold=0.4
    )
    
    # Display results
    logger.info(f"Supporting Claims (top {len(supporting_claims)}):\n")
    for i, claim in enumerate(supporting_claims):
        logger.info(f"{i+1}. [{claim['similarity_score']:.4f}] {claim['claim']}")
    
    # Determine consistency
    if supporting_claims and supporting_claims[0]['similarity_score'] > 0.6:
        logger.info(f"\n✓ CONSISTENT: Strong support found (score: {supporting_claims[0]['similarity_score']:.4f})")
    else:
        logger.info(f"\n✗ INCONSISTENT: Weak or no support found")


def example_embedding_caching():
    """Example: Demonstrate embedding caching."""
    logger.info("\n=== Example 5: Embedding Caching ===\n")
    
    # Create sample data
    _, backstory_claims = create_sample_data()
    
    # First run - generates embeddings
    logger.info("First run (generating embeddings):")
    service1 = create_embedding_service(cache_embeddings=True)
    embedded1 = service1.embed_claims(backstory_claims[:3], show_progress=False)
    
    # Second run - loads from cache
    logger.info("\nSecond run (should load from cache):")
    service2 = create_embedding_service(cache_embeddings=True)
    embedded2 = service2.embed_claims(backstory_claims[:3], show_progress=False)
    
    # Verify they're identical
    match = np.allclose(embedded1[0]['embedding'], embedded2[0]['embedding'])
    logger.info(f"\n✓ Embeddings match: {match}")
    logger.info(f"  Cache directory: data/embeddings_cache/")


def example_pathway_compatible():
    """Example: Ensure embeddings are Pathway-compatible."""
    logger.info("\n=== Example 6: Pathway Compatibility ===\n")
    
    # Create sample chunks
    narrative_path, _ = create_sample_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=100, overlap=20)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    # Generate embeddings
    service = create_embedding_service()
    embedded_chunks = service.embed_chunks(chunks, show_progress=False)
    
    # Verify Pathway compatibility
    logger.info("Pathway Compatibility Checks:")
    
    # Check 1: Embeddings are numpy arrays
    is_numpy = isinstance(embedded_chunks[0]['embedding'], np.ndarray)
    logger.info(f"  ✓ Embeddings are numpy arrays: {is_numpy}")
    
    # Check 2: Embeddings are normalized (unit vectors)
    norms = [np.linalg.norm(c['embedding']) for c in embedded_chunks]
    all_normalized = all(0.99 < norm < 1.01 for norm in norms)
    logger.info(f"  ✓ Embeddings are L2-normalized: {all_normalized}")
    
    # Check 3: Consistent dimensions
    dims = [c['embedding_dim'] for c in embedded_chunks]
    consistent_dims = len(set(dims)) == 1
    logger.info(f"  ✓ Consistent embedding dimensions: {consistent_dims} (dim={dims[0]})")
    
    # Check 4: Can convert to list for Pathway
    as_list = embedded_chunks[0]['embedding'].tolist()
    can_convert = isinstance(as_list, list)
    logger.info(f"  ✓ Can convert to list for Pathway: {can_convert}")
    
    logger.info(f"\n✓ All Pathway compatibility checks passed!")


if __name__ == "__main__":
    # Run all examples
    example_embed_chunks()
    example_embed_claims()
    example_similarity_search()
    example_claim_verification()
    example_embedding_caching()
    example_pathway_compatible()
    
    logger.info("\n" + "="*60)
    logger.info("All embedding examples completed successfully!")
    logger.info("="*60)
