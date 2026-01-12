"""
Example demonstrating claim-evidence mapping.
Shows how to map backstory claims to narrative chunks with relevance scores.
"""

import logging
import json
from pathlib import Path

from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import (
    create_claim_evidence_mapping,
    analyze_claim_support
)
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_data():
    """Create sample narrative and backstory for testing."""
    # Create narrative
    narrative_path = Path("data/narratives/mapping_test_narrative.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    narrative = """
Chapter 1: The Village

Aria grew up in Thornhaven, a quiet farming village in the Northern Mountains. Her parents, 
Marcus and Elena, worked the fields from dawn to dusk. They were kind but simple folk who 
knew nothing of magic or prophecies.

When Aria was seven years old, something extraordinary happened. While helping her father 
repair a fence, a tool slipped from his grasp. Without thinking, Aria reached out her hand 
and the hammer floated back to her. Her parents were terrified by this display of magic.

Chapter 2: The Grandmother's Secret

Old Vera, Aria's grandmother, was the only one who wasn't afraid. She had seen magic before, 
in her younger days when she fought alongside mages in the Border Wars. Vera recognized that 
Aria possessed a rare gift that needed proper training.

Late one night, Vera told Aria about an ancient prophecy. It spoke of a child born with the 
mark of the crescent moon who would read the old runes and unite the realms. Aria had such 
a birthmark on her shoulder, though she'd never paid it much attention.

Chapter 3: Journey to the Academy

At age twelve, Aria left Thornhaven for the Academy of Light. The journey took three weeks 
through dangerous mountain passes. Vera gave her a silver pendant shaped like a crescent moon, 
saying it had been in their family for generations.

Master Elara greeted Aria at the Academy gates. She was a stern woman with piercing blue eyes 
who had trained hundreds of students over forty years. Elara immediately recognized Aria's 
potential and took her as a personal apprentice.

Chapter 4: The Difficult Years

Aria's first years at the Academy were challenging. While other students could summon fire 
or manipulate water effortlessly, Aria's magic remained unpredictable and weak. She felt like 
a failure and often thought about returning home to her village.

Master Elara was patient but demanding. She pushed Aria to meditate for hours, study ancient 
texts, and practice control exercises. "Power without discipline is chaos," Elara would say. 
"Your gift is greater than you know, but it requires understanding."

Chapter 5: The Awakening

Everything changed in Aria's fourth year. During a history lesson, she noticed strange symbols 
in an old book that none of her classmates could see. When she touched the page, the runes 
glowed with golden light. Master Elara revealed that this was the gift of rune-reading, seen 
only once in a generation.

This discovery changed how others viewed Aria. Students who had mocked her now treated her 
with respect. The Academy masters discussed her fate in hushed tones. Aria realized she might 
truly be the prophesied one her grandmother had spoken of.

Chapter 6: Purpose and Destiny

As graduation approached, Aria's goals became clear. She wanted to find the lost temples of 
the First Mages and recover the fragments of the Staff of Ages. More than that, she hoped 
to bring peace to the fractured kingdoms that had warred for too long.

Master Elara warned her that the path ahead would be dangerous. Dark forces sought the temples 
too, and not everyone would welcome a unifier. But Aria felt ready. Her years of struggle had 
forged her into someone strong enough to face whatever challenges lay ahead.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Create backstory
    backstory = """
Aria was born in a small farming village called Thornhaven. Her parents were simple farmers 
with no magical abilities. Her grandmother, Vera, had been a warrior in her youth and knew 
about magic and prophecies.

At age seven, Aria accidentally levitated a tool, revealing her magical powers. Her parents 
were frightened, but Vera recognized her potential. Vera believed Aria was the prophesied 
child mentioned in ancient texts.

At twelve years old, Aria was sent to the Academy of Light to study magic. She assumed 
training would be easy, but discovered it required great discipline. Her mentor, Master Elara, 
was a demanding teacher who believed in Aria's potential.

Aria struggled for years with weak and unpredictable magic. She wanted to give up and return 
home. However, she eventually discovered she could read ancient runes, a rare gift that proved 
she was special.

Aria hoped to unite the fractured kingdoms and bring peace to the realm. She felt destined to 
find the lost temples and recover powerful artifacts. Master Elara expected Aria would face 
great dangers on this path.
"""
    
    return str(narrative_path), backstory


def example_basic_mapping():
    """Example: Basic claim-evidence mapping."""
    logger.info("\n=== Example 1: Basic Claim-Evidence Mapping ===\n")
    
    # Setup
    narrative_path, backstory = create_test_data()
    
    # Load and chunk narrative
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    # Decompose backstory into claims
    claims = decompose_backstory(backstory, story_id="aria_backstory")
    
    logger.info(f"Created {len(chunks)} chunks and {len(claims)} claims\n")
    
    # Create claim-evidence mapping
    mapper = create_claim_evidence_mapping(
        claims=claims,
        chunks=chunks,
        top_k=3,
        relevance_threshold=0.3
    )
    
    # Display summary
    summary = mapper.get_evidence_summary()
    logger.info("Mapping Summary:")
    logger.info(f"  Total evidence pairs: {summary['total_evidence_pairs']}")
    logger.info(f"  Unique claims: {summary['unique_claims']}")
    logger.info(f"  Unique chunks: {summary['unique_chunks']}")
    logger.info(f"  Avg evidence per claim: {summary['avg_evidence_per_claim']:.1f}")
    logger.info(f"  Avg relevance score: {summary['avg_relevance_score']:.3f}")
    
    return mapper, claims


def example_view_evidence_for_claim():
    """Example: View evidence for specific claims."""
    logger.info("\n=== Example 2: Evidence for Specific Claims ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Show evidence for first few claims
    for i, claim in enumerate(claims[:3]):
        evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
        
        logger.info(f"\nClaim {i+1} [{claim.claim_type}]:")
        logger.info(f"  Text: {claim.text}")
        logger.info(f"  Evidence chunks ({len(evidence_list)}):")
        
        for j, evidence in enumerate(evidence_list):
            logger.info(f"\n  Chunk {j+1} (Relevance: {evidence.relevance_score:.3f}):")
            logger.info(f"    {evidence.chunk_content[:150]}...")


def example_shared_evidence():
    """Example: Find chunks that support multiple claims."""
    logger.info("\n=== Example 3: Shared Evidence Chunks ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Find shared chunks
    shared_chunks = mapper.get_shared_evidence_chunks()
    
    logger.info(f"Found {len(shared_chunks)} chunks serving as evidence for multiple claims\n")
    
    # Show details for shared chunks
    for chunk_id, claim_ids in list(shared_chunks.items())[:3]:
        logger.info(f"\nChunk: {chunk_id}")
        logger.info(f"  Supports {len(claim_ids)} claims:")
        
        for claim_id in claim_ids:
            evidence_list = mapper.get_claims_for_chunk(chunk_id)
            for evidence in evidence_list:
                if evidence.claim_id == claim_id:
                    logger.info(f"    - [{evidence.claim_type}] {evidence.claim_text[:80]}...")
                    logger.info(f"      Relevance: {evidence.relevance_score:.3f}")


def example_claim_support_analysis():
    """Example: Analyze support for each claim."""
    logger.info("\n=== Example 4: Claim Support Analysis ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Analyze support
    analysis = analyze_claim_support(mapper, claims)
    
    # Sort by support score
    sorted_claims = sorted(
        analysis.items(),
        key=lambda x: x[1]['support_score'],
        reverse=True
    )
    
    logger.info("Claims ranked by support:\n")
    for i, (claim_id, info) in enumerate(sorted_claims[:5]):
        logger.info(f"{i+1}. Support Score: {info['support_score']:.3f}")
        logger.info(f"   Type: {info['claim_type']}")
        logger.info(f"   Text: {info['claim_text'][:100]}...")
        logger.info(f"   Evidence count: {info['evidence_count']}")
        logger.info(f"   Avg relevance: {info['avg_relevance']:.3f}\n")


def example_high_low_support():
    """Example: Compare high vs low support claims."""
    logger.info("\n=== Example 5: High vs Low Support Claims ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Analyze support
    analysis = analyze_claim_support(mapper, claims)
    
    # Find highest and lowest support
    sorted_claims = sorted(analysis.items(), key=lambda x: x[1]['support_score'], reverse=True)
    
    if sorted_claims:
        # Highest support
        high_claim_id, high_info = sorted_claims[0]
        logger.info("HIGHEST SUPPORT CLAIM:")
        logger.info(f"  Score: {high_info['support_score']:.3f}")
        logger.info(f"  Text: {high_info['claim_text']}")
        logger.info(f"  Evidence count: {high_info['evidence_count']}")
        
        # Show evidence
        evidence_list = mapper.get_evidence_for_claim(high_claim_id)
        logger.info(f"\n  Top evidence:")
        for evidence in evidence_list[:2]:
            logger.info(f"    [{evidence.relevance_score:.3f}] {evidence.chunk_content[:100]}...")
        
        # Lowest support
        if len(sorted_claims) > 1:
            low_claim_id, low_info = sorted_claims[-1]
            logger.info(f"\n\nLOWEST SUPPORT CLAIM:")
            logger.info(f"  Score: {low_info['support_score']:.3f}")
            logger.info(f"  Text: {low_info['claim_text']}")
            logger.info(f"  Evidence count: {low_info['evidence_count']}")


def example_export_mappings():
    """Example: Export claim-evidence mappings."""
    logger.info("\n=== Example 6: Export Claim-Evidence Mappings ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Export all evidence pairs
    evidence_pairs = mapper.export_evidence_pairs()
    
    # Save to JSON
    output_path = Path("data/claims/claim_evidence_mappings.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(evidence_pairs, f, indent=2, default=str)
    
    logger.info(f"Exported {len(evidence_pairs)} evidence pairs to {output_path}")
    
    # Show sample mapping
    logger.info("\nSample Evidence Pair:")
    logger.info(json.dumps(evidence_pairs[0], indent=2, default=str))


def example_relevance_filtering():
    """Example: Filter by relevance threshold."""
    logger.info("\n=== Example 7: Relevance Filtering ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Test different thresholds
    thresholds = [0.3, 0.5, 0.7]
    
    logger.info("Evidence pairs by relevance threshold:\n")
    for threshold in thresholds:
        filtered = mapper.filter_by_relevance(threshold)
        logger.info(f"  Threshold {threshold:.1f}: {len(filtered)} pairs")
    
    # Show high-relevance pairs
    high_relevance = mapper.filter_by_relevance(0.6)
    
    logger.info(f"\n\nHigh-relevance evidence (≥0.6):")
    for evidence in high_relevance[:3]:
        logger.info(f"\n  Claim: {evidence.claim_text[:80]}...")
        logger.info(f"  Chunk: {evidence.chunk_content[:100]}...")
        logger.info(f"  Relevance: {evidence.relevance_score:.3f}")


def example_coverage_analysis():
    """Example: Analyze claim coverage."""
    logger.info("\n=== Example 8: Claim Coverage Analysis ===\n")
    
    mapper, claims = example_basic_mapping()
    
    # Analyze which claims have evidence
    claims_with_evidence = 0
    claims_without_evidence = 0
    
    for claim in claims:
        evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
        if evidence_list:
            claims_with_evidence += 1
        else:
            claims_without_evidence += 1
    
    coverage = claims_with_evidence / len(claims) * 100 if claims else 0
    
    logger.info(f"Claim Coverage Analysis:")
    logger.info(f"  Total claims: {len(claims)}")
    logger.info(f"  Claims with evidence: {claims_with_evidence}")
    logger.info(f"  Claims without evidence: {claims_without_evidence}")
    logger.info(f"  Coverage: {coverage:.1f}%")
    
    # Show claims without evidence
    if claims_without_evidence > 0:
        logger.info(f"\n  Claims without evidence:")
        for claim in claims:
            evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
            if not evidence_list:
                logger.info(f"    - [{claim.claim_type}] {claim.text[:80]}...")


if __name__ == "__main__":
    # Run all examples
    example_basic_mapping()
    example_view_evidence_for_claim()
    example_shared_evidence()
    example_claim_support_analysis()
    example_high_low_support()
    example_export_mappings()
    example_relevance_filtering()
    example_coverage_analysis()
    
    logger.info("\n" + "="*60)
    logger.info("All claim-evidence mapping examples completed!")
    logger.info("="*60)
