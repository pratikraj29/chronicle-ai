"""
Example demonstrating CSV results generation.
Shows how to create results.csv with story_id, prediction, rationale columns.
"""

import logging
from pathlib import Path

from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_claims
from reasoning.global_consistency_classifier import classify_global_consistency
from reasoning.evidence_rationale import generate_evidence_rationales
from evaluation.csv_generator import (
    ResultsCSVGenerator,
    generate_results_csv,
    generate_results_csv_batch,
    validate_csv_format,
    print_csv_preview
)
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_stories():
    """Create multiple test stories for batch processing."""
    data_dir = Path("data/narratives")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Story 1: Consistent
    story1 = """
John was born in Boston in 1985. His parents were teachers who encouraged his love
of reading. At age ten, he discovered science fiction and dreamed of becoming an
astronaut. He studied physics at MIT and graduated in 2007. After graduation, he
applied to NASA and was accepted into the astronaut training program. He trained
for three years and completed his first space mission in 2012.
"""
    backstory1 = """
John was born in Boston to teacher parents. He loved science fiction as a child
and wanted to be an astronaut. He studied physics at MIT and joined NASA after
graduating. He became an astronaut and went to space.
"""
    
    with open(data_dir / "story1.txt", 'w', encoding='utf-8') as f:
        f.write(story1)
    
    # Story 2: Inconsistent
    story2 = """
Maria grew up in rural Mexico, the daughter of farmers. She never attended school
because her family needed her to work in the fields. At age sixteen, she married
Pedro, a local carpenter. They had three children and lived a simple life in their
small village. Maria never learned to read or write, but she was known for her
wisdom and kindness.
"""
    backstory2 = """
Maria was born in New York City to wealthy parents. She attended Harvard University
and studied literature. She became a famous author, publishing ten bestselling
novels. She never married and lived alone in a Manhattan penthouse.
"""
    
    with open(data_dir / "story2.txt", 'w', encoding='utf-8') as f:
        f.write(story2)
    
    # Story 3: Mixed
    story3 = """
Alex was a talented musician from Seattle. He learned piano at age five and
composed his first song at age twelve. He moved to Los Angeles to pursue a
music career and struggled for years. Eventually, he got his big break when
a famous producer discovered him. He released his debut album in 2020.
"""
    backstory3 = """
Alex was a musician from Seattle who learned piano young. He moved to New York
to pursue acting. He became a famous movie star and won an Oscar.
"""
    
    with open(data_dir / "story3.txt", 'w', encoding='utf-8') as f:
        f.write(story3)
    
    return [
        ("story1", story1, backstory1),
        ("story2", story2, backstory2),
        ("story3", story3, backstory3)
    ]


def process_single_story(story_id: str, narrative: str, backstory: str):
    """Process a single story and return results."""
    # Chunk narrative
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative, story_id)
    
    # Decompose backstory
    claims = decompose_backstory(backstory, story_id)
    
    # Map evidence
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    
    # Evaluate consistency
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Global classification
    result = classify_global_consistency(evaluations)
    
    # Generate rationales
    rationales = generate_evidence_rationales(claims, evaluations)
    
    return {
        'story_id': story_id,
        'prediction': result.is_consistent,
        'rationales': rationales,
        'global_result': result
    }


def example_single_story_csv():
    """Example: Generate CSV for a single story."""
    logger.info("\n=== Example 1: Single Story CSV Generation ===\n")
    
    # Create test data
    stories = create_test_stories()
    story_id, narrative, backstory = stories[0]
    
    # Process
    result = process_single_story(story_id, narrative, backstory)
    
    # Generate CSV
    output_path = "output/single_story_results.csv"
    generate_results_csv(
        story_id=result['story_id'],
        prediction=result['prediction'],
        rationales=result['rationales'],
        global_result=result['global_result'],
        output_path=output_path
    )
    
    logger.info(f"\nGenerated {output_path}")
    
    # Preview
    print_csv_preview(output_path, num_rows=1)
    
    # Validate
    is_valid = validate_csv_format(output_path)
    logger.info(f"CSV valid: {is_valid}")


def example_batch_csv():
    """Example: Generate CSV for multiple stories."""
    logger.info("\n=== Example 2: Batch CSV Generation ===\n")
    
    # Create test data
    stories = create_test_stories()
    
    # Process all stories
    results = []
    for story_id, narrative, backstory in stories:
        logger.info(f"Processing {story_id}...")
        result = process_single_story(story_id, narrative, backstory)
        results.append(result)
    
    # Generate batch CSV
    output_path = "output/batch_results.csv"
    generate_results_csv_batch(results, output_path)
    
    logger.info(f"\nGenerated {output_path}")
    
    # Preview
    print_csv_preview(output_path, num_rows=3)
    
    # Validate
    is_valid = validate_csv_format(output_path)
    logger.info(f"CSV valid: {is_valid}")


def example_append_mode():
    """Example: Append results incrementally."""
    logger.info("\n=== Example 3: Incremental CSV Generation ===\n")
    
    stories = create_test_stories()
    output_path = "output/incremental_results.csv"
    
    # Remove existing file
    output_file = Path(output_path)
    if output_file.exists():
        output_file.unlink()
    
    generator = ResultsCSVGenerator(output_path)
    
    # Process and append each story
    for story_id, narrative, backstory in stories:
        logger.info(f"Processing {story_id}...")
        result = process_single_story(story_id, narrative, backstory)
        
        # Select best rationale
        if result['rationales']:
            best_rationale = max(
                result['rationales'].values(),
                key=lambda r: abs(r.consistency_score)
            )
            rationale_text = best_rationale.excerpt
        else:
            rationale_text = result['global_result'].reasoning[:200]
        
        # Append to CSV
        generator.append_to_csv(
            story_id=result['story_id'],
            prediction=result['prediction'],
            rationale_text=rationale_text
        )
    
    logger.info(f"\nGenerated {output_path} incrementally")
    
    # Preview
    print_csv_preview(output_path, num_rows=3)


def example_custom_format():
    """Example: Demonstrate CSV format requirements."""
    logger.info("\n=== Example 4: CSV Format Requirements ===\n")
    
    output_path = "output/format_example_results.csv"
    
    # Create simple example
    generator = ResultsCSVGenerator(output_path)
    
    example_results = [
        {
            'story_id': 'story_001',
            'prediction': 1,
            'rationales': {},
            'global_result': None
        },
        {
            'story_id': 'story_002',
            'prediction': 0,
            'rationales': {},
            'global_result': None
        }
    ]
    
    # Manually set rationales
    from reasoning.evidence_rationale import EvidenceRationale
    
    example_results[0]['rationales'] = {
        'claim1': EvidenceRationale(
            claim_id='claim1',
            claim_text='Test claim',
            rationale_type='support',
            excerpt='The narrative clearly states that the character was born in Boston.',
            source_chunk_id='chunk1',
            relevance_score=0.9,
            consistency_score=0.8
        )
    }
    
    example_results[1]['rationales'] = {
        'claim1': EvidenceRationale(
            claim_id='claim1',
            claim_text='Test claim',
            rationale_type='contradict',
            excerpt='The text explicitly mentions the character never attended school.',
            source_chunk_id='chunk1',
            relevance_score=0.85,
            consistency_score=-0.7
        )
    }
    
    generator.generate_csv_batch(example_results)
    
    logger.info("\nCSV Format Requirements:")
    logger.info("- Column 1: story_id (string identifier)")
    logger.info("- Column 2: prediction (0 or 1)")
    logger.info("- Column 3: rationale (1-2 line verbatim excerpt)")
    logger.info("")
    
    # Preview
    print_csv_preview(output_path, num_rows=2)
    
    # Validate
    is_valid = validate_csv_format(output_path)
    logger.info(f"\nCSV valid: {is_valid}")


def example_hackathon_submission():
    """Example: Generate final hackathon submission file."""
    logger.info("\n=== Example 5: Hackathon Submission File ===\n")
    
    # Process test stories
    stories = create_test_stories()
    results = []
    
    for story_id, narrative, backstory in stories:
        logger.info(f"Processing {story_id}...")
        result = process_single_story(story_id, narrative, backstory)
        results.append(result)
    
    # Generate final submission CSV
    output_path = "results.csv"  # Standard submission filename
    generate_results_csv_batch(results, output_path)
    
    logger.info(f"\n{'='*60}")
    logger.info("HACKATHON SUBMISSION GENERATED")
    logger.info(f"{'='*60}")
    logger.info(f"File: {output_path}")
    logger.info(f"Stories processed: {len(results)}")
    
    # Preview
    print_csv_preview(output_path, num_rows=5)
    
    # Validate
    is_valid = validate_csv_format(output_path)
    
    if is_valid:
        logger.info("\n✓ Submission file is valid and ready for upload!")
    else:
        logger.error("\n✗ Submission file has validation errors!")
    
    # Summary
    logger.info(f"\nResults Summary:")
    for result in results:
        pred_text = "CONSISTENT" if result['prediction'] == 1 else "INCONSISTENT"
        logger.info(f"  {result['story_id']}: {pred_text}")


if __name__ == "__main__":
    # Run all examples
    example_single_story_csv()
    example_batch_csv()
    example_append_mode()
    example_custom_format()
    example_hackathon_submission()
    
    logger.info("\n" + "="*60)
    logger.info("All CSV generation examples completed!")
    logger.info("="*60)
