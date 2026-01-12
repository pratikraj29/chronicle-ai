"""
Example demonstrating global consistency classification.
Shows how claim-level scores aggregate into final binary decision.
"""

import logging
import json
from pathlib import Path

from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_claims
from reasoning.global_consistency_classifier import (
    GlobalConsistencyClassifier,
    classify_global_consistency,
    get_binary_decision,
    explain_decision
)
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_consistent_scenario():
    """Create a scenario where backstory mostly matches narrative."""
    narrative_path = Path("data/narratives/consistent_test.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    narrative = """
Chapter 1: The Beginning

Marcus was born in the small village of Thornhaven, nestled in the Northern Mountains.
His parents, William and Sarah, were skilled blacksmiths who taught him the trade from
a young age. As a child, Marcus showed exceptional talent with metalwork, creating
intricate designs that amazed the village elders.

When Marcus turned fifteen, tragedy struck. A terrible fire consumed the village smithy,
killing his parents. Orphaned and devastated, Marcus was taken in by his uncle Gerard,
a merchant who lived in the coastal city of Windport.

Chapter 2: New Beginnings

In Windport, Marcus worked at his uncle's trading post, learning the ways of commerce.
However, his heart remained with metalwork. He spent his evenings in a small workshop
behind the trading post, continuing to hone his blacksmithing skills.

At age twenty, Marcus met Elena, a talented weaver whose family owned a textile shop
nearby. They fell in love and married within the year. Elena supported Marcus's dream
of becoming a master blacksmith, even when it meant financial hardship.

Chapter 3: The Quest

Marcus heard legends of the ancient Forge of Souls, hidden deep in the Crimson Mountains.
It was said that any weapon forged there would be unbreakable. Driven by ambition and
the desire to honor his parents' legacy, Marcus set out on a quest to find it.

The journey took three years. Marcus faced bandits, harsh weather, and treacherous
mountain passes. Elena waited faithfully in Windport, managing the trading post and
their modest savings.

When Marcus finally found the Forge of Souls, he crafted a magnificent sword that
gleamed with an otherworldly light. He named it "Legacy" in honor of his parents.

Chapter 4: Return and Recognition

Marcus returned to Windport at age twenty-three, reuniting with Elena. He opened
his own smithy and quickly gained fame for his extraordinary craftsmanship. The
sword Legacy became legendary, and nobles from distant lands sought his services.

Marcus never forgot his roots in Thornhaven or the parents who taught him everything.
He remained humble despite his success, often creating tools for poor farmers without
charge, remembering his own humble beginnings.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Backstory that mostly matches
    backstory = """
Marcus was born in Thornhaven, a mountain village, to blacksmith parents William and Sarah.
At fifteen, his parents died in a smithy fire, and his uncle Gerard took him in. Marcus
moved to Windport to live with Gerard.

In Windport, Marcus worked at a trading post but continued blacksmithing in his spare time.
At twenty, he married Elena, a weaver. Marcus sought the legendary Forge of Souls to create
an unbreakable weapon and honor his parents.

After three years of searching, Marcus found the forge and created a sword called Legacy.
He returned to Windport at twenty-three and opened a successful smithy, becoming famous
for his craftsmanship while remaining humble.
"""
    
    return str(narrative_path), backstory


def create_inconsistent_scenario():
    """Create a scenario with major contradictions."""
    narrative_path = Path("data/narratives/inconsistent_test.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Same narrative as before
    narrative = """
Chapter 1: The Beginning

Marcus was born in the small village of Thornhaven, nestled in the Northern Mountains.
His parents, William and Sarah, were skilled blacksmiths who taught him the trade from
a young age. As a child, Marcus showed exceptional talent with metalwork, creating
intricate designs that amazed the village elders.

When Marcus turned fifteen, tragedy struck. A terrible fire consumed the village smithy,
killing his parents. Orphaned and devastated, Marcus was taken in by his uncle Gerard,
a merchant who lived in the coastal city of Windport.

Chapter 2: New Beginnings

In Windport, Marcus worked at his uncle's trading post, learning the ways of commerce.
However, his heart remained with metalwork. He spent his evenings in a small workshop
behind the trading post, continuing to hone his blacksmithing skills.

At age twenty, Marcus met Elena, a talented weaver whose family owned a textile shop
nearby. They fell in love and married within the year. Elena supported Marcus's dream
of becoming a master blacksmith, even when it meant financial hardship.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Backstory with multiple contradictions
    backstory = """
Marcus was born in the capital city of Silverton to wealthy merchant parents. His parents
never taught him any trade. At age twelve, his parents died in a shipwreck, and he was
raised by his aunt Miranda in the desert city of Sandholm.

Marcus never learned blacksmithing and instead became a scholar studying ancient texts.
At eighteen, he married Isabella, a noble's daughter. Marcus sought the legendary Crown
of Kings to gain political power and wealth.

After one year of searching, Marcus found the crown and became ruler of the northern
territories at age nineteen.
"""
    
    return str(narrative_path), backstory


def example_consistent_classification():
    """Example: Classify a mostly consistent backstory."""
    logger.info("\n=== Example 1: Consistent Backstory Classification ===\n")
    
    # Setup
    narrative_path, backstory = create_consistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Classify
    result = classify_global_consistency(evaluations)
    
    logger.info(explain_decision(result))
    
    return result


def example_inconsistent_classification():
    """Example: Classify a contradictory backstory."""
    logger.info("\n=== Example 2: Inconsistent Backstory Classification ===\n")
    
    # Setup
    narrative_path, backstory = create_inconsistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus_wrong")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Classify
    result = classify_global_consistency(evaluations)
    
    logger.info(explain_decision(result))
    
    return result


def example_contradiction_veto():
    """Example: Show how strong contradictions override supports."""
    logger.info("\n=== Example 3: Contradiction Veto Power ===\n")
    
    # Get both scenarios
    consistent_result = example_consistent_classification()
    inconsistent_result = example_inconsistent_classification()
    
    logger.info("\n\nCOMPARISON:")
    logger.info(f"\nConsistent Scenario:")
    logger.info(f"  Binary Decision: {consistent_result.is_consistent}")
    logger.info(f"  Global Score: {consistent_result.global_score:.3f}")
    logger.info(f"  Contradictions: {consistent_result.contradicted_claims}")
    
    logger.info(f"\nInconsistent Scenario:")
    logger.info(f"  Binary Decision: {inconsistent_result.is_consistent}")
    logger.info(f"  Global Score: {inconsistent_result.global_score:.3f}")
    logger.info(f"  Contradictions: {inconsistent_result.contradicted_claims}")
    
    logger.info("\nNote how contradictions in the second scenario override any supports!")


def example_quick_binary_decision():
    """Example: Get just the binary decision quickly."""
    logger.info("\n=== Example 4: Quick Binary Decision ===\n")
    
    narrative_path, backstory = create_consistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus_quick")
    mapper = create_claim_evidence_mapping(claims, chunks)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Quick decision
    decision = get_binary_decision(evaluations)
    
    logger.info(f"Binary Decision: {decision}")
    logger.info(f"Interpretation: {'CONSISTENT' if decision == 1 else 'INCONSISTENT'}")


def example_custom_weights():
    """Example: Customize contradiction weighting."""
    logger.info("\n=== Example 5: Custom Contradiction Weights ===\n")
    
    narrative_path, backstory = create_inconsistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus_weights")
    mapper = create_claim_evidence_mapping(claims, chunks)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Try different weights
    logger.info("\nWith standard weight (3.0):")
    result1 = classify_global_consistency(evaluations, contradiction_weight=3.0)
    logger.info(f"  Decision: {result1.is_consistent}, Score: {result1.global_score:.3f}")
    
    logger.info("\nWith higher weight (5.0) - more sensitive to contradictions:")
    result2 = classify_global_consistency(evaluations, contradiction_weight=5.0)
    logger.info(f"  Decision: {result2.is_consistent}, Score: {result2.global_score:.3f}")
    
    logger.info("\nWith lower weight (1.5) - less sensitive to contradictions:")
    result3 = classify_global_consistency(evaluations, contradiction_weight=1.5)
    logger.info(f"  Decision: {result3.is_consistent}, Score: {result3.global_score:.3f}")


def example_threshold_sensitivity():
    """Example: Show effect of different thresholds."""
    logger.info("\n=== Example 6: Threshold Sensitivity ===\n")
    
    narrative_path, backstory = create_consistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus_threshold")
    mapper = create_claim_evidence_mapping(claims, chunks)
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Try different thresholds
    thresholds = [0.1, 0.3, 0.5, 0.7]
    
    logger.info("\nThreshold sensitivity analysis:")
    for threshold in thresholds:
        result = classify_global_consistency(
            evaluations,
            consistency_threshold=threshold
        )
        logger.info(
            f"  Threshold {threshold:.1f}: "
            f"Decision={result.is_consistent}, "
            f"Score={result.global_score:.3f}, "
            f"Confidence={result.confidence:.3f}"
        )


def example_export_decision():
    """Example: Export decision to JSON."""
    logger.info("\n=== Example 7: Export Decision ===\n")
    
    narrative_path, backstory = create_consistent_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, "marcus_export")
    mapper = create_claim_evidence_mapping(claims, chunks)
    evaluations = evaluate_all_claims(claims, mapper)
    
    result = classify_global_consistency(evaluations)
    
    # Export
    output_path = Path("data/decisions/global_decision.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, indent=2)
    
    logger.info(f"Exported decision to {output_path}")
    logger.info(f"\nDecision: {result.is_consistent}")
    logger.info(f"Confidence: {result.confidence:.1%}")


if __name__ == "__main__":
    # Run all examples
    example_consistent_classification()
    example_inconsistent_classification()
    example_contradiction_veto()
    example_quick_binary_decision()
    example_custom_weights()
    example_threshold_sensitivity()
    example_export_decision()
    
    logger.info("\n" + "="*60)
    logger.info("All global classification examples completed!")
    logger.info("="*60)
