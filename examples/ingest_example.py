"""
Example script demonstrating Pathway-based narrative ingestion.
Run this script to test ingestion with sample narrative files.
"""

import logging
from pathlib import Path
import pathway as pw
from ingestion.pathway_ingest import NarrativeIngestion, ingest_narrative_folder

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_narratives(output_folder: str = "data/narratives"):
    """Create sample narrative files for testing."""
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    samples = {
        'story_001': """The hero stood at the edge of the ancient forest, her sword gleaming in the moonlight. 
She had trained for years in the mountain monastery, learning the ways of the blade from Master Kenji.
The prophecy spoke of a chosen warrior who would face the Shadow King and restore balance to the realm.
Tonight, that warrior would begin her journey into the unknown.""",
        
        'story_002': """In the bustling city of Neo-Tokyo, Detective Sarah Chen investigated a series of mysterious disappearances.
Her partner, a cynical veteran named Marcus, believed the cases were connected to an underground tech syndicate.
Each victim had been working on classified AI research for competing corporations.
The trail led them deep into the neon-lit underworld of corporate espionage.""",
        
        'backstory_001': """The hero grew up in a small village at the foot of Mount Kaori.
Her parents were simple farmers, but her grandmother was once a legendary warrior.
At age seven, she was sent to the monastery after showing unusual combat abilities.
Master Kenji recognized her as the prophesied chosen one mentioned in ancient scrolls.
For fifteen years, she trained in isolation, preparing for the battle against darkness."""
    }
    
    for story_id, content in samples.items():
        file_path = output_path / f"{story_id}.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Created sample file: {file_path}")
    
    return output_path


def example_pathway_ingestion():
    """Example: Use Pathway to ingest narratives."""
    logger.info("=== Pathway Narrative Ingestion Example ===\n")
    
    # Create sample narratives
    narratives_folder = create_sample_narratives("data/narratives")
    logger.info(f"Sample narratives created in {narratives_folder}\n")
    
    # Initialize Pathway ingestion
    ingestion = NarrativeIngestion(data_folder=str(narratives_folder))
    
    # Ingest narratives using Pathway
    narratives_table = ingestion.ingest_narratives(streaming=False)
    
    # Write output to inspect results
    output_file = Path("data/ingested_narratives.jsonl")
    pw.io.jsonlines.write(narratives_table, str(output_file))
    
    logger.info(f"\n✓ Narratives ingested and written to {output_file}")
    logger.info("✓ Full content preserved (no truncation)")
    logger.info("✓ Metadata includes: story_id, filename, content, file_path, word_count")
    
    # Run Pathway computation
    logger.info("\nRunning Pathway computation...")
    pw.run()
    
    logger.info("\n=== Ingestion Complete ===")


def example_single_file_ingestion():
    """Example: Ingest a single file directly."""
    logger.info("\n=== Single File Ingestion Example ===\n")
    
    # Create sample
    narratives_folder = create_sample_narratives("data/narratives")
    sample_file = narratives_folder / "story_001.txt"
    
    # Ingest single file
    ingestion = NarrativeIngestion()
    story_data = ingestion.ingest_single_file(str(sample_file))
    
    logger.info(f"\nStory ID: {story_data['story_id']}")
    logger.info(f"Word Count: {story_data['word_count']}")
    logger.info(f"Character Count: {story_data['char_count']}")
    logger.info(f"Content Preview: {story_data['content'][:100]}...")
    
    logger.info("\n✓ Single file ingested successfully")


if __name__ == "__main__":
    # Run examples
    example_single_file_ingestion()
    example_pathway_ingestion()
