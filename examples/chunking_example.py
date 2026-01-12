"""
Example demonstrating semantic chunking for long narratives.
Shows chunking strategies for 100k+ word documents.
"""

import logging
from pathlib import Path
from ingestion.chunker import SemanticChunker, chunk_long_narrative, get_chunking_stats
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_long_narrative_sample(output_path: str = "data/narratives/long_story.txt"):
    """Create a sample long narrative for testing chunking."""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate a longer narrative with multiple paragraphs
    paragraphs = []
    
    # Story beginning
    paragraphs.append("""In the ancient kingdom of Eldoria, a prophecy foretold the coming of a hero who would unite the fractured realms. The land had been divided for centuries, with five kingdoms constantly at war over resources and ancient grudges. The common people suffered while nobles plotted in their castles.""")
    
    paragraphs.append("""Princess Aria of the Northern Kingdom had grown tired of the endless conflict. Unlike her father, King Aldric, she believed in diplomacy and unity. She spent her youth studying ancient texts in the royal library, searching for clues about the legendary Hero of Light mentioned in the prophecy.""")
    
    paragraphs.append("""One fateful evening, a mysterious stranger arrived at the castle gates. Cloaked in shadows, the figure carried a message that would change everything. The stranger revealed himself as Keeper Zephyr, guardian of the Sacred Scrolls, and he bore news that the time of the prophecy was at hand.""")
    
    # Middle section - expand significantly
    for i in range(20):
        paragraphs.append(f"""Chapter {i+1}: The journey took Aria through treacherous mountains and dark forests. She encountered allies and enemies, each teaching her valuable lessons about leadership and sacrifice. The path to unity was far more difficult than she had imagined. Ancient magic stirred in the forgotten places of the world, and creatures long thought extinct began to emerge from their hidden sanctuaries.""")
        
        paragraphs.append(f"""In the village of Thornhaven, Aria met a skilled warrior named Marcus who agreed to join her quest. He had his own reasons for seeking the truth behind the prophecy. Together, they uncovered secrets that had been buried for a thousand years. The more they learned, the more complex the situation became. Political intrigue intertwined with ancient magical forces.""")
    
    # Add backstory sections
    for i in range(15):
        paragraphs.append(f"""Backstory Fragment {i+1}: Long before the kingdoms were divided, there existed a unified empire ruled by the Council of Mages. They wielded immense power and maintained peace through a delicate balance of magical forces. However, corruption slowly crept into their ranks. A group of dark mages known as the Shadow Conclave sought to overthrow the council and claim absolute power. The resulting war devastated the continent.""")
    
    # Climax
    paragraphs.append("""The final confrontation took place at the Tower of Eternity, where the boundaries between worlds were thinnest. Aria and her companions faced the resurrected Shadow Lord, who had been manipulating events from beyond the veil of death. The battle raged for three days and nights, shaking the very foundations of reality.""")
    
    paragraphs.append("""In the end, it was not martial might that won the day, but compassion and understanding. Aria discovered that the Shadow Lord was once a member of the original Council, corrupted by fear and ambition. By showing mercy and offering redemption, she broke the cycle of hatred that had plagued the land for so long.""")
    
    # Resolution
    paragraphs.append("""The five kingdoms were finally united under a new charter of peace. Aria became not a queen, but a mediator, ensuring that power was distributed fairly among all the realms. The prophecy was fulfilled, though not in the way anyone had expected. Magic returned to the world in a balanced form, neither too strong nor too weak.""")
    
    paragraphs.append("""Years passed, and Aria's legend grew. Children across the united kingdoms heard stories of the Princess who became a Peacemaker. Her name was remembered not for conquest, but for compassion. And in the quiet moments, when the sun set over the restored lands, the people would look to the horizon and remember that true heroism lies not in destroying enemies, but in making them into friends.""")
    
    # Combine into full text
    full_text = '\n\n'.join(paragraphs)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_text)
    
    word_count = len(full_text.split())
    logger.info(f"Created long narrative sample: {output_path} ({word_count:,} words)")
    
    return output_path, word_count


def example_basic_chunking():
    """Example: Basic sliding window chunking."""
    logger.info("\n=== Example 1: Basic Sliding Window Chunking ===\n")
    
    # Create sample narrative
    file_path, word_count = create_long_narrative_sample()
    
    # Load narrative
    loader = BatchNarrativeLoader()
    narrative = loader._load_single_narrative(Path(file_path))
    
    # Chunk with basic sliding window
    chunks = chunk_long_narrative(
        text=narrative['content'],
        story_id=narrative['story_id'],
        chunk_size=500,
        overlap=100,
        preserve_paragraphs=False
    )
    
    # Display results
    logger.info(f"Original narrative: {word_count:,} words")
    logger.info(f"Created {len(chunks)} chunks")
    logger.info(f"First chunk: {chunks[0]['word_count']} words")
    logger.info(f"Last chunk: {chunks[-1]['word_count']} words")
    
    stats = get_chunking_stats(chunks)
    logger.info(f"\nChunking Statistics:")
    for key, value in stats.items():
        logger.info(f"  {key}: {value}")


def example_paragraph_aware_chunking():
    """Example: Paragraph-aware chunking for better semantic coherence."""
    logger.info("\n=== Example 2: Paragraph-Aware Chunking ===\n")
    
    # Create sample narrative
    file_path, word_count = create_long_narrative_sample()
    
    # Load narrative
    loader = BatchNarrativeLoader()
    narrative = loader._load_single_narrative(Path(file_path))
    
    # Chunk with paragraph preservation
    chunks = chunk_long_narrative(
        text=narrative['content'],
        story_id=narrative['story_id'],
        chunk_size=800,
        overlap=150,
        preserve_paragraphs=True
    )
    
    # Display results
    logger.info(f"Original narrative: {word_count:,} words")
    logger.info(f"Created {len(chunks)} chunks (paragraph-aware)")
    
    # Show first few chunks
    for i, chunk in enumerate(chunks[:3]):
        logger.info(f"\nChunk {i}:")
        logger.info(f"  Words: {chunk['word_count']}")
        logger.info(f"  Paragraphs: {chunk.get('paragraph_count', 'N/A')}")
        logger.info(f"  Has overlap: {chunk['has_overlap']}")
        logger.info(f"  Preview: {chunk['content'][:100]}...")
    
    stats = get_chunking_stats(chunks)
    logger.info(f"\nChunking Statistics:")
    for key, value in stats.items():
        logger.info(f"  {key}: {value}")


def example_large_narrative_chunking():
    """Example: Chunking configuration for 100k+ word narratives."""
    logger.info("\n=== Example 3: Configuration for 100k+ Word Narratives ===\n")
    
    # Create sample narrative
    file_path, word_count = create_long_narrative_sample()
    
    # Load narrative
    loader = BatchNarrativeLoader()
    narrative = loader._load_single_narrative(Path(file_path))
    
    # Configure chunker for very long documents
    chunker = SemanticChunker(
        chunk_size=1000,      # Larger chunks for efficiency
        overlap=200,          # Substantial overlap for context
        preserve_paragraphs=True,
        min_chunk_size=100
    )
    
    chunks = chunker.chunk_narrative(
        text=narrative['content'],
        story_id=narrative['story_id']
    )
    
    # Analysis
    logger.info(f"Original narrative: {word_count:,} words")
    logger.info(f"Chunk configuration: 1000 words/chunk, 200 word overlap")
    logger.info(f"Total chunks created: {len(chunks)}")
    
    stats = get_chunking_stats(chunks)
    logger.info(f"\nChunking Statistics:")
    logger.info(f"  Total chunks: {stats['total_chunks']}")
    logger.info(f"  Average chunk size: {stats['avg_chunk_size']:.1f} words")
    logger.info(f"  Min/Max chunk size: {stats['min_chunk_size']}/{stats['max_chunk_size']} words")
    logger.info(f"  Chunks with overlap: {stats['chunks_with_overlap']}")
    logger.info(f"  Preserves paragraphs: {stats['preserves_paragraphs']}")
    
    # Demonstrate overlap
    if len(chunks) >= 2:
        logger.info(f"\n=== Overlap Demonstration ===")
        chunk1_end = chunks[0]['content'][-100:]
        chunk2_start = chunks[1]['content'][:100]
        logger.info(f"Chunk 0 end: ...{chunk1_end}")
        logger.info(f"Chunk 1 start: {chunk2_start}...")


def example_batch_chunking():
    """Example: Chunk multiple narratives in batch."""
    logger.info("\n=== Example 4: Batch Chunking Multiple Narratives ===\n")
    
    # Create sample narrative
    create_long_narrative_sample()
    
    # Load all narratives from folder
    loader = BatchNarrativeLoader("data/narratives")
    narratives = loader.load_all_narratives()
    
    # Chunk all narratives
    chunker = SemanticChunker(
        chunk_size=800,
        overlap=150,
        preserve_paragraphs=True
    )
    
    all_chunks = chunker.chunk_multiple_narratives(narratives)
    
    # Display results
    logger.info(f"Processed {len(narratives)} narratives")
    logger.info(f"Total chunks created: {len(all_chunks)}")
    
    # Group by story
    chunks_by_story = {}
    for chunk in all_chunks:
        story_id = chunk['story_id']
        chunks_by_story[story_id] = chunks_by_story.get(story_id, 0) + 1
    
    logger.info("\nChunks per story:")
    for story_id, count in chunks_by_story.items():
        logger.info(f"  {story_id}: {count} chunks")


if __name__ == "__main__":
    # Run examples
    example_basic_chunking()
    example_paragraph_aware_chunking()
    example_large_narrative_chunking()
    example_batch_chunking()
    
    logger.info("\n=== All chunking examples completed ===")
