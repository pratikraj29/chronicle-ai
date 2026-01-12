"""
Example demonstrating evidence rationale generation.
Shows how to extract concise, verbatim excerpts for claims.
"""

import logging
import json
from pathlib import Path

from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_claims
from reasoning.evidence_rationale import (
    EvidenceRationaleGenerator,
    generate_evidence_rationales,
    format_rationales_report,
    export_rationales_to_json
)
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_data():
    """Create test narrative and backstory."""
    narrative_path = Path("data/narratives/rationale_test.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    narrative = """
Chapter 1: The Scholar's Origins

Elena was born in the ancient library-city of Lumina, where knowledge was more valuable 
than gold. Her mother, Sophia, served as the Head Librarian, maintaining the vast 
collection of manuscripts and scrolls. Her father, Thomas, was a cartographer who mapped 
distant lands.

From age five, Elena spent her days wandering the towering shelves of the Great Library. 
She learned to read in three languages before most children learned to write their names. 
The librarians would often find her asleep among stacks of books, a different text each 
night.

Chapter 2: The Gift of Memory

At age ten, Elena demonstrated an extraordinary ability—perfect recall of everything she 
read. The scholars tested her extensively and confirmed she possessed what they called 
"bibliographic memory." She could recite entire volumes verbatim after a single reading.

Master Aldric, the chief scholar, took Elena as his personal apprentice. Under his 
guidance, she studied philosophy, mathematics, history, and the natural sciences. By 
fifteen, she had read more books than most scholars read in a lifetime.

Chapter 3: The Quest for the Lost Codex

When Elena turned eighteen, she learned of the legendary Codex Eternus—a book said to 
contain all knowledge of the ancients. It had been lost for centuries. Driven by 
insatiable curiosity, Elena embarked on a quest to find it.

She traveled through deserts, crossed mountain ranges, and explored forgotten ruins. 
In each place, she found fragments—scraps of parchment, cryptic inscriptions, ancient 
maps. She documented everything meticulously in her journal.

After three years of searching, Elena discovered the Codex in a hidden chamber beneath 
the ruins of an ancient temple. The moment she opened it, she understood—it was written 
in a language no one had spoken for a thousand years. But with her gift, she would 
decipher it.

Chapter 4: Return and Legacy

Elena returned to Lumina at age twenty-one, carrying the Codex Eternus. She spent the 
next five years translating it, revealing secrets of astronomy, medicine, and engineering 
that revolutionized her world. She became known as Elena the Wise, the greatest scholar 
of her generation.

Despite her fame, Elena remained humble. She continued to work in the Great Library, 
teaching young students and sharing her knowledge freely. Her mother Sophia was proud 
beyond words, though her father Thomas had passed away during her journey.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Backstory with mix of accurate and inaccurate claims
    backstory = """
Elena was born in Lumina, a city of warriors and merchants. Her mother was a merchant 
who sold rare books. Elena learned to read at age ten and had average memory skills.

At fifteen, she became interested in adventure and treasure hunting. She learned sword 
fighting from Master Aldric, a legendary warrior.

At twenty, Elena sought the Diamond Crown, a legendary treasure. She searched for one 
year and found it in a mountain cave. She returned to Lumina wealthy and famous.
"""
    
    return str(narrative_path), backstory


def example_basic_rationale_generation():
    """Example: Generate basic evidence rationales."""
    logger.info("\n=== Example 1: Basic Rationale Generation ===\n")
    
    # Setup
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Generate rationales
    rationales = generate_evidence_rationales(claims, evaluations)
    
    logger.info(f"Generated {len(rationales)} rationales\n")
    
    # Show first few
    for i, (claim_id, rationale) in enumerate(list(rationales.items())[:3]):
        logger.info(f"Rationale {i+1}:")
        logger.info(f"  Claim: {rationale.claim_text[:80]}...")
        logger.info(f"  Type: {rationale.rationale_type}")
        logger.info(f"  Excerpt: \"{rationale.excerpt}\"")
        logger.info(f"  Score: {rationale.consistency_score:.3f}\n")
    
    return rationales


def example_formatted_report():
    """Example: Generate formatted rationale report."""
    logger.info("\n=== Example 2: Formatted Rationale Report ===\n")
    
    # Setup
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_report")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    rationales = generate_evidence_rationales(claims, evaluations)
    
    # Generate report
    report = format_rationales_report(rationales, include_scores=True)
    
    logger.info("\n" + report)


def example_supporting_vs_contradicting():
    """Example: Separate supporting and contradicting evidence."""
    logger.info("\n=== Example 3: Supporting vs Contradicting Evidence ===\n")
    
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_separate")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    rationales = generate_evidence_rationales(claims, evaluations)
    
    # Separate by type
    supporting = [r for r in rationales.values() if r.rationale_type == 'support']
    contradicting = [r for r in rationales.values() if r.rationale_type == 'contradict']
    
    logger.info(f"\n✓ SUPPORTING EVIDENCE ({len(supporting)}):\n")
    for rationale in supporting:
        logger.info(f"  • {rationale.claim_text[:60]}...")
        logger.info(f"    \"{rationale.excerpt}\"\n")
    
    logger.info(f"\n✗ CONTRADICTING EVIDENCE ({len(contradicting)}):\n")
    for rationale in contradicting:
        logger.info(f"  • {rationale.claim_text[:60]}...")
        logger.info(f"    \"{rationale.excerpt}\"\n")


def example_custom_excerpt_length():
    """Example: Customize excerpt length."""
    logger.info("\n=== Example 4: Custom Excerpt Lengths ===\n")
    
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_custom")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Try different lengths
    logger.info("\nShort excerpts (100 chars):")
    generator_short = EvidenceRationaleGenerator(max_excerpt_chars=100)
    rationales_short = generator_short.generate_all_rationales(claims, evaluations)
    for r in list(rationales_short.values())[:2]:
        logger.info(f"  \"{r.excerpt}\"")
    
    logger.info("\nMedium excerpts (200 chars):")
    generator_medium = EvidenceRationaleGenerator(max_excerpt_chars=200)
    rationales_medium = generator_medium.generate_all_rationales(claims, evaluations)
    for r in list(rationales_medium.values())[:2]:
        logger.info(f"  \"{r.excerpt}\"")
    
    logger.info("\nLong excerpts (300 chars):")
    generator_long = EvidenceRationaleGenerator(max_excerpt_chars=300)
    rationales_long = generator_long.generate_all_rationales(claims, evaluations)
    for r in list(rationales_long.values())[:2]:
        logger.info(f"  \"{r.excerpt}\"")


def example_verbatim_verification():
    """Example: Verify excerpts are verbatim from narrative."""
    logger.info("\n=== Example 5: Verbatim Verification ===\n")
    
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_verify")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    rationales = generate_evidence_rationales(claims, evaluations)
    
    # Verify each excerpt appears in narrative
    narrative_text = narrative['content']
    
    logger.info("Verifying excerpts are verbatim from narrative...\n")
    
    for claim_id, rationale in list(rationales.items())[:5]:
        # Remove ellipsis if present
        excerpt_clean = rationale.excerpt.replace('...', '')
        
        # Check if excerpt (or substantial portion) appears in narrative
        is_verbatim = excerpt_clean in narrative_text
        
        logger.info(f"Claim: {rationale.claim_text[:60]}...")
        logger.info(f"Excerpt: \"{rationale.excerpt}\"")
        logger.info(f"Verbatim: {'✓ YES' if is_verbatim else '✗ NO (truncated)'}\n")


def example_export_rationales():
    """Example: Export rationales to JSON."""
    logger.info("\n=== Example 6: Export Rationales ===\n")
    
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_export")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    rationales = generate_evidence_rationales(claims, evaluations)
    
    # Export to JSON
    output_path = Path("data/rationales/evidence_rationales.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    rationales_list = export_rationales_to_json(rationales)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(rationales_list, f, indent=2)
    
    logger.info(f"Exported {len(rationales_list)} rationales to {output_path}")
    
    # Also save formatted report
    report_path = Path("data/rationales/evidence_report.txt")
    report = format_rationales_report(rationales)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    logger.info(f"Saved formatted report to {report_path}")


def example_single_line_rationales():
    """Example: Generate minimal 1-line rationales."""
    logger.info("\n=== Example 7: Single-Line Rationales ===\n")
    
    narrative_path, backstory = create_test_data()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "elena_oneline")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Generate with single sentence limit
    generator = EvidenceRationaleGenerator(
        max_excerpt_chars=150,
        max_sentences=1
    )
    rationales = generator.generate_all_rationales(claims, evaluations)
    
    logger.info("Single-line evidence rationales:\n")
    
    for i, rationale in enumerate(rationales.values(), 1):
        symbol = "✓" if rationale.rationale_type == 'support' else "✗"
        logger.info(f"{i}. {symbol} {rationale.claim_text[:50]}...")
        logger.info(f"   \"{rationale.excerpt}\"\n")


if __name__ == "__main__":
    # Run all examples
    example_basic_rationale_generation()
    example_formatted_report()
    example_supporting_vs_contradicting()
    example_custom_excerpt_length()
    example_verbatim_verification()
    example_export_rationales()
    example_single_line_rationales()
    
    logger.info("\n" + "="*60)
    logger.info("All evidence rationale examples completed!")
    logger.info("="*60)
