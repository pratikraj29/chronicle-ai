"""
Example demonstrating Pathway-based vector store for long document retrieval.
Shows retrieval of narrative chunks given backstory claims.
"""

import logging
from pathlib import Path

from models.embedding_service import create_embedding_service
from retrieval.vector_store import VectorStoreRetriever, create_vector_store
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_long_narrative():
    """Create a sample long narrative for retrieval testing."""
    narrative_path = Path("data/narratives/retrieval_test.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    narrative = """The Chronicles of Aria: Part I

Chapter 1: The Academy Years

Aria began her training at the Academy of Light when she was just twelve years old. The Academy, 
nestled high in the Northern Mountains, was renowned across the realm for producing the finest warriors 
and mages. Her mentor, Master Elara, was a stern but fair teacher who had fought in the Great War 
thirty years prior.

During her first year, Aria struggled with basic elemental magic. Unlike her classmates who could 
summon flames or manipulate water with ease, her abilities seemed dormant. Master Elara assured her 
that some students were late bloomers, and that patience was as important as power.

By her third year, something changed. During a meditation exercise, Aria discovered she could read 
ancient runes—a rare gift that only appeared once in a generation. Master Elara revealed that Aria 
was likely the chosen one mentioned in the prophecy of the Oracle of Dawn.

Chapter 2: The Prophecy Revealed

The prophecy, written one thousand years ago, spoke of a warrior who would unite light and shadow. 
This warrior would be marked by three signs: the ability to read ancient runes, a birthmark shaped 
like a crescent moon, and a connection to the First Mages who built the temples of power.

Aria had the birthmark—her grandmother had noticed it when she was born. The rune reading ability 
was now confirmed. But the connection to the First Mages remained a mystery. Master Elara suggested 
that Aria's destiny would become clearer when she ventured beyond the Academy walls.

Chapter 3: The Village Origins

Before the Academy, Aria lived in a small farming village called Thornhaven. Her parents, Marcus and 
Elena, were simple farmers who grew wheat and raised sheep. They had no magical abilities and were 
initially frightened when Aria displayed unusual powers as a child.

Her grandmother, however, was different. Old Vera had been a warrior in her youth, though she never 
spoke of those days. When Aria turned seven and accidentally levitated a farming tool, Vera knew it 
was time to send the girl to the Academy. She gave Aria a pendant that had been in the family for 
generations—a silver crescent moon.

Chapter 4: The Shadow Realm Threat

Unknown to Aria during her training, dark forces were gathering in the Shadow Realm. The Shadow King, 
thought to be defeated in the Great War, had been slowly regenerating his power. His goal was to 
corrupt the temples built by the First Mages and use their power to plunge the world into eternal 
darkness.

The First Mages had built seven temples across the realm, each containing a fragment of the Staff of 
Ages. This legendary artifact was the only thing powerful enough to seal away darkness permanently. 
The temples were hidden and protected by ancient magic—only someone with the gift of rune reading 
could find them.

Chapter 5: The Journey Begins

At age seventeen, Aria graduated from the Academy with highest honors. Master Elara gave her a final 
warning: "The path ahead is dangerous. You will face betrayal, loss, and trials that will test not 
just your power, but your heart. Remember that true strength comes from compassion, not conquest."

Aria set out with two companions: Kael, a skilled archer from the Eastern Kingdoms, and Lyra, a 
healer with knowledge of forbidden magic. Together, they would search for the temples and recover 
the fragments of the Staff of Ages before the Shadow King could corrupt them.

Their first destination was the Temple of Dawn, said to be hidden in the Whispering Woods. According 
to Master Elara's research, this temple contained the first fragment and would test Aria's ability 
to combine light and shadow magic—a forbidden practice that had been outlawed for centuries.

Chapter 6: The Truth About Dark Magic

What the Academy never taught was that dark magic itself wasn't evil—it was a tool, like any other. 
The corruption came from how it was used and the intentions of the wielder. The First Mages understood 
this balance, which is why they built the temples to maintain equilibrium between light and shadow.

The prophecy spoke of uniting these forces because the realm needed both to survive. Pure light would 
burn away all mystery and wonder. Pure shadow would consume all hope and joy. Only balance could 
ensure prosperity.

Aria would have to unlearn much of what the Academy taught her. She would have to trust her instincts 
and embrace powers that others feared. This was the true test of the chosen one.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    logger.info(f"Created sample narrative: {narrative_path}")
    return str(narrative_path)


def example_basic_retrieval():
    """Example: Basic retrieval with backstory claim."""
    logger.info("\n=== Example 1: Basic Retrieval ===\n")
    
    # Create and load narrative
    narrative_path = create_sample_long_narrative()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    # Chunk narrative
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    logger.info(f"Created {len(chunks)} chunks from narrative\n")
    
    # Create vector store
    embedding_service = create_embedding_service()
    vector_store = create_vector_store(chunks, embedding_service)
    
    # Backstory claim
    claim = "The hero trained at the Academy of Light under Master Elara."
    logger.info(f"Backstory Claim: {claim}\n")
    
    # Retrieve relevant chunks
    results = vector_store.retrieve_for_claim(
        claim=claim,
        top_k=3,
        similarity_threshold=0.3
    )
    
    # Display results
    logger.info(f"Retrieved {len(results)} relevant chunks:\n")
    for i, result in enumerate(results):
        logger.info(f"Rank {i+1} - Similarity: {result['similarity_score']:.4f}")
        logger.info(f"Chunk {result['chunk_index']}: {result['content'][:150]}...\n")


def example_multiple_claims():
    """Example: Retrieve chunks for multiple backstory claims."""
    logger.info("\n=== Example 2: Multiple Claims Retrieval ===\n")
    
    # Setup
    narrative_path = create_sample_long_narrative()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    vector_store = create_vector_store(chunks)
    
    # Multiple backstory claims
    claims = [
        "Aria can read ancient runes, which is a rare gift.",
        "The First Mages built seven temples to maintain balance.",
        "Aria's parents were simple farmers with no magic.",
        "The Shadow King wants to corrupt the temples.",
        "The Staff of Ages has fragments hidden in temples."
    ]
    
    logger.info("Backstory Claims:")
    for i, claim in enumerate(claims):
        logger.info(f"{i+1}. {claim}")
    logger.info("")
    
    # Batch retrieval
    all_results = vector_store.batch_retrieve(
        queries=claims,
        top_k=2,
        similarity_threshold=0.3
    )
    
    # Display results
    for i, (claim, results) in enumerate(zip(claims, all_results)):
        logger.info(f"\nClaim {i+1}: {claim}")
        logger.info(f"Top {len(results)} matches:")
        for j, result in enumerate(results):
            logger.info(f"  {j+1}. [Score: {result['similarity_score']:.3f}] Chunk {result['chunk_index']}")


def example_claim_verification():
    """Example: Verify claims against narrative using retrieval."""
    logger.info("\n=== Example 3: Claim Verification ===\n")
    
    # Setup
    narrative_path = create_sample_long_narrative()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    vector_store = create_vector_store(chunks)
    
    # Claims to verify (mix of true and false)
    test_claims = [
        {
            'claim': "Aria studied at the Academy of Light under Master Elara.",
            'expected': True
        },
        {
            'claim': "Aria's grandmother was once a legendary warrior.",
            'expected': True
        },
        {
            'claim': "The Shadow King was permanently destroyed in the Great War.",
            'expected': False
        },
        {
            'claim': "The prophecy requires uniting light and shadow magic.",
            'expected': True
        },
        {
            'claim': "Dark magic is inherently evil and must be avoided.",
            'expected': False
        }
    ]
    
    # Verify each claim
    verification_threshold = 0.5
    
    logger.info("Claim Verification Results:\n")
    
    for test in test_claims:
        claim = test['claim']
        expected = test['expected']
        
        results = vector_store.retrieve_for_claim(
            claim=claim,
            top_k=1,
            similarity_threshold=0.0  # Get best match regardless
        )
        
        if results:
            top_score = results[0]['similarity_score']
            verified = top_score >= verification_threshold
            
            status = "✓ VERIFIED" if verified else "✗ NOT VERIFIED"
            correctness = "CORRECT" if verified == expected else "INCORRECT"
            
            logger.info(f"{status} (Score: {top_score:.3f}) - {correctness}")
            logger.info(f"  Claim: {claim}")
            logger.info(f"  Best Match: {results[0]['content'][:100]}...\n")


def example_threshold_comparison():
    """Example: Compare results with different similarity thresholds."""
    logger.info("\n=== Example 4: Similarity Threshold Impact ===\n")
    
    # Setup
    narrative_path = create_sample_long_narrative()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    vector_store = create_vector_store(chunks)
    
    # Single claim
    claim = "What powers and abilities does Aria possess?"
    logger.info(f"Query: {claim}\n")
    
    # Test different thresholds
    thresholds = [0.0, 0.2, 0.4, 0.6]
    
    for threshold in thresholds:
        results = vector_store.retrieve(
            query=claim,
            top_k=10,
            similarity_threshold=threshold
        )
        
        logger.info(f"Threshold {threshold:.1f}: Retrieved {len(results)} chunks")
        if results:
            scores = [r['similarity_score'] for r in results]
            logger.info(f"  Score range: {min(scores):.3f} - {max(scores):.3f}")
        logger.info("")


def example_retrieval_statistics():
    """Example: Analyze retrieval quality with statistics."""
    logger.info("\n=== Example 5: Retrieval Statistics ===\n")
    
    # Setup
    narrative_path = create_sample_long_narrative()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    vector_store = create_vector_store(chunks)
    
    # Multiple diverse queries
    queries = [
        "Academy training and education",
        "Prophecy and chosen one",
        "Family background and origins",
        "Shadow Realm and dark forces",
        "Temples and artifacts",
        "Magic abilities and powers"
    ]
    
    all_results = vector_store.batch_retrieve(queries, top_k=5, similarity_threshold=0.2)
    
    # Calculate statistics
    total_queries = len(queries)
    total_results = sum(len(r) for r in all_results)
    avg_results = total_results / total_queries
    
    all_scores = [r['similarity_score'] for results in all_results for r in results]
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
    max_score = max(all_scores) if all_scores else 0
    min_score = min(all_scores) if all_scores else 0
    
    logger.info("Retrieval Statistics:")
    logger.info(f"  Total queries: {total_queries}")
    logger.info(f"  Total chunks indexed: {len(chunks)}")
    logger.info(f"  Total results returned: {total_results}")
    logger.info(f"  Average results per query: {avg_results:.1f}")
    logger.info(f"  Average similarity score: {avg_score:.3f}")
    logger.info(f"  Score range: {min_score:.3f} - {max_score:.3f}")
    
    # Coverage analysis
    retrieved_chunks = set()
    for results in all_results:
        for r in results:
            retrieved_chunks.add(r['chunk_id'])
    
    coverage = len(retrieved_chunks) / len(chunks) * 100
    logger.info(f"  Chunk coverage: {coverage:.1f}% ({len(retrieved_chunks)}/{len(chunks)})")


if __name__ == "__main__":
    # Run all examples
    example_basic_retrieval()
    example_multiple_claims()
    example_claim_verification()
    example_threshold_comparison()
    example_retrieval_statistics()
    
    logger.info("\n" + "="*60)
    logger.info("All vector store retrieval examples completed!")
    logger.info("="*60)
