"""
Example demonstrating backstory decomposition into atomic claims.
Shows extraction of events, beliefs, motivations, and assumptions.
"""

import logging
import json
from pathlib import Path

from reasoning.claim_decomposer import (
    ClaimDecomposer,
    decompose_backstory,
    claims_to_dict_list,
    get_claim_summary
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_backstories():
    """Create sample backstories for testing."""
    backstories = {
        'aria_backstory': """
Aria was born in a small farming village called Thornhaven. Her parents, Marcus and Elena, 
were simple farmers who had no magical abilities. When Aria was seven years old, she 
accidentally levitated a farming tool, which frightened her parents.

Her grandmother, Old Vera, had been a warrior in her youth. Vera knew that Aria was special 
and believed that the girl would fulfill an ancient prophecy. She wanted to protect Aria 
from those who might fear her powers.

At age twelve, Aria was sent to the Academy of Light to train under Master Elara. She 
assumed the training would be easy, but quickly learned that mastering magic required 
discipline and patience. Master Elara thought that Aria had the potential to become 
the greatest mage of her generation.

Aria hoped to one day unite the fractured kingdoms and bring peace to the realm. She 
studied ancient texts and trained tirelessly. Before her graduation, she discovered 
she could read ancient runes, a gift that only appeared once in a generation.
""",
        
        'villain_backstory': """
Lord Malachar grew up in the shadow of his older brother, who was favored by their father. 
He believed that he deserved the throne and felt betrayed when his brother was chosen as 
heir. This rejection fueled a deep resentment that would define his life.

As a young man, Malachar studied dark magic in secret. He wanted to prove his worth and 
sought power that would surpass his brother's. He assumed that power alone would earn 
him respect and legitimacy.

After his brother became king, Malachar was exiled for practicing forbidden magic. He 
felt this was unjust and vowed revenge. He expected that others would rally to his 
cause, but found himself alone and bitter. This isolation only strengthened his resolve 
to claim what he believed was rightfully his.
"""
    }
    
    return backstories


def example_basic_decomposition():
    """Example: Basic backstory decomposition."""
    logger.info("\n=== Example 1: Basic Backstory Decomposition ===\n")
    
    backstories = create_sample_backstories()
    aria_backstory = backstories['aria_backstory']
    
    # Decompose backstory
    claims = decompose_backstory(aria_backstory, story_id="aria")
    
    logger.info(f"Decomposed backstory into {len(claims)} atomic claims\n")
    
    # Display first few claims
    for i, claim in enumerate(claims[:5]):
        logger.info(f"Claim {i+1}:")
        logger.info(f"  Type: {claim.claim_type}")
        logger.info(f"  Text: {claim.text}")
        if claim.temporal_marker:
            logger.info(f"  Temporal: {claim.temporal_marker}")
        logger.info("")


def example_categorized_claims():
    """Example: Categorize claims by type."""
    logger.info("\n=== Example 2: Claims Categorized by Type ===\n")
    
    backstories = create_sample_backstories()
    aria_backstory = backstories['aria_backstory']
    
    # Decompose and categorize
    decomposer = ClaimDecomposer()
    claims = decomposer.decompose(aria_backstory, story_id="aria")
    categorized = decomposer.categorize_claims_by_type(claims)
    
    # Display by category
    for claim_type, claim_list in categorized.items():
        if claim_list:
            logger.info(f"\n{claim_type.upper()} Claims ({len(claim_list)}):")
            for claim in claim_list:
                logger.info(f"  - {claim.text}")


def example_early_life_claims():
    """Example: Extract early-life events specifically."""
    logger.info("\n=== Example 3: Early-Life Claims ===\n")
    
    backstories = create_sample_backstories()
    aria_backstory = backstories['aria_backstory']
    
    # Decompose
    decomposer = ClaimDecomposer()
    claims = decomposer.decompose(aria_backstory, story_id="aria")
    
    # Get early life claims
    early_claims = decomposer.get_early_life_claims(claims)
    
    logger.info(f"Found {len(early_claims)} early-life claims:\n")
    for claim in early_claims:
        logger.info(f"[{claim.claim_type}] {claim.text}")
        if claim.temporal_marker:
            logger.info(f"  → Temporal: {claim.temporal_marker}")
        logger.info("")


def example_beliefs_and_motivations():
    """Example: Extract beliefs and motivations."""
    logger.info("\n=== Example 4: Beliefs and Motivations ===\n")
    
    backstories = create_sample_backstories()
    villain_backstory = backstories['villain_backstory']
    
    # Decompose
    decomposer = ClaimDecomposer()
    claims = decomposer.decompose(villain_backstory, story_id="malachar")
    categorized = decomposer.categorize_claims_by_type(claims)
    
    # Display beliefs
    logger.info("BELIEFS:")
    for claim in categorized['belief']:
        logger.info(f"  - {claim.text}")
        if claim.object:
            logger.info(f"    Content: {claim.object}")
    
    logger.info("\nMOTIVATIONS:")
    for claim in categorized['motivation']:
        logger.info(f"  - {claim.text}")
        if claim.object:
            logger.info(f"    Goal: {claim.object}")
    
    logger.info("\nASSUMPTIONS:")
    for claim in categorized['assumption']:
        logger.info(f"  - {claim.text}")
        if claim.object:
            logger.info(f"    Content: {claim.object}")


def example_claim_summary():
    """Example: Get claim summary statistics."""
    logger.info("\n=== Example 5: Claim Summary Statistics ===\n")
    
    backstories = create_sample_backstories()
    
    for name, backstory in backstories.items():
        logger.info(f"\n{name.upper()}:")
        
        claims = decompose_backstory(backstory, story_id=name)
        summary = get_claim_summary(claims)
        
        logger.info(f"  Total claims: {summary['total_claims']}")
        logger.info(f"  Claims with temporal markers: {summary['with_temporal_markers']}")
        logger.info(f"  Average confidence: {summary['average_confidence']:.2f}")
        logger.info("  By type:")
        for claim_type, count in summary['by_type'].items():
            logger.info(f"    - {claim_type}: {count}")


def example_structured_output():
    """Example: Export claims as structured data."""
    logger.info("\n=== Example 6: Structured Claim Export ===\n")
    
    backstories = create_sample_backstories()
    aria_backstory = backstories['aria_backstory']
    
    # Decompose
    claims = decompose_backstory(aria_backstory, story_id="aria")
    
    # Convert to dictionaries
    claims_dict = claims_to_dict_list(claims)
    
    # Save to JSON
    output_path = Path("data/claims/aria_claims.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(claims_dict, f, indent=2, default=str)
    
    logger.info(f"Saved {len(claims_dict)} claims to {output_path}")
    
    # Display sample structured claim
    logger.info("\nSample Structured Claim:")
    logger.info(json.dumps(claims_dict[0], indent=2, default=str))


def example_claim_filtering():
    """Example: Filter claims by various criteria."""
    logger.info("\n=== Example 7: Claim Filtering ===\n")
    
    backstories = create_sample_backstories()
    aria_backstory = backstories['aria_backstory']
    
    decomposer = ClaimDecomposer()
    claims = decomposer.decompose(aria_backstory, story_id="aria")
    
    # Filter high-confidence claims
    high_confidence = [c for c in claims if c.confidence >= 0.9]
    logger.info(f"High confidence claims (≥0.9): {len(high_confidence)}")
    
    # Filter by specific type
    events = [c for c in claims if c.claim_type == 'event']
    logger.info(f"Event claims: {len(events)}")
    
    # Filter by temporal period
    temporal_claims = decomposer.filter_by_temporal(claims, ['age', 'twelve', 'seven'])
    logger.info(f"Claims with specific ages: {len(temporal_claims)}")
    
    logger.info("\nAge-specific claims:")
    for claim in temporal_claims:
        logger.info(f"  [{claim.temporal_marker}] {claim.text}")


def example_multi_backstory_analysis():
    """Example: Analyze multiple backstories."""
    logger.info("\n=== Example 8: Multi-Backstory Analysis ===\n")
    
    backstories = create_sample_backstories()
    
    all_claims = {}
    for name, backstory in backstories.items():
        claims = decompose_backstory(backstory, story_id=name)
        all_claims[name] = claims
    
    # Compare claim distributions
    logger.info("Claim Distribution Comparison:\n")
    logger.info(f"{'Backstory':<20} {'Total':<10} {'Events':<10} {'Beliefs':<10} {'Motivations':<10}")
    logger.info("-" * 60)
    
    for name, claims in all_claims.items():
        decomposer = ClaimDecomposer()
        categorized = decomposer.categorize_claims_by_type(claims)
        
        total = len(claims)
        events = len(categorized['event'])
        beliefs = len(categorized['belief'])
        motivations = len(categorized['motivation'])
        
        logger.info(f"{name:<20} {total:<10} {events:<10} {beliefs:<10} {motivations:<10}")


if __name__ == "__main__":
    # Run all examples
    example_basic_decomposition()
    example_categorized_claims()
    example_early_life_claims()
    example_beliefs_and_motivations()
    example_claim_summary()
    example_structured_output()
    example_claim_filtering()
    example_multi_backstory_analysis()
    
    logger.info("\n" + "="*60)
    logger.info("All claim decomposition examples completed!")
    logger.info("="*60)
