"""
Example demonstrating consistency evaluation.
Shows how to evaluate whether narrative chunks support, contradict, or constrain claims.
"""

import logging
import json
from pathlib import Path

from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import (
    ConsistencyEvaluator,
    evaluate_all_claims,
    get_consistency_summary
)
from ingestion.chunker import SemanticChunker
from ingestion.batch_loader import BatchNarrativeLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_scenario():
    """Create narrative and backstory with varying consistency."""
    narrative_path = Path("data/narratives/consistency_test.txt")
    narrative_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Narrative with some facts that match and some that don't
    narrative = """
Chapter 1: Origins

Aria was born in Thornhaven, a farming village in the Northern Mountains. Her parents, 
Marcus and Elena, were hardworking farmers who knew nothing of magic. They lived a simple 
life, content with their crops and livestock.

When Aria was seven years old, something extraordinary happened during harvest season. 
A farming tool fell from the barn roof, heading straight for her father. Aria instinctively 
reached out, and the tool froze in midair before gently floating to the ground. Her parents 
were shocked and frightened by this display of power.

Chapter 2: The Wise Grandmother

Old Vera, Aria's grandmother, was different from her parents. She had fought in the Border 
Wars decades ago and had seen magic before. When she witnessed Aria's abilities, she knew 
the girl was special. Vera believed that Aria fulfilled an ancient prophecy about a child 
marked by the crescent moon.

Vera told Aria stories of the old days, of mages who could move mountains and warriors who 
commanded the elements. She said that Aria's gift was rare and precious, something to be 
nurtured, not feared.

Chapter 3: The Academy

At age twelve, Aria departed for the Academy of Light in the Eastern Kingdom. The journey 
took two weeks by caravan through mountain passes and dense forests. Vera gave Aria a silver 
pendant shaped like a crescent moon before she left.

Master Elara welcomed Aria to the Academy. She was a stern but fair instructor who had 
trained students for over thirty years. Elara recognized Aria's potential immediately and 
decided to mentor her personally.

Chapter 4: Challenges and Growth

Aria's early years at the Academy were extremely difficult. Her magic was wild and 
uncontrollable. While other students could conjure flames with a thought, Aria struggled 
to produce even a spark. She felt inadequate and considered leaving several times.

Master Elara pushed Aria hard, making her practice meditation and control exercises for 
hours each day. "Your power is like a river," Elara explained. "Right now it flows wild, 
but with discipline, you can channel it precisely."

After three years of intense training, Aria had a breakthrough. During a test, she discovered 
she could read ancient runes—glowing symbols that appeared on old texts. This was a gift that 
appeared only once every few generations.

Chapter 5: Purpose

As Aria matured, her goals crystallized. She wanted to prevent the wars that had devastated 
the land in her grandmother's time. She hoped to find peaceful solutions to conflicts between 
the kingdoms. Master Elara supported this vision, believing Aria had the wisdom and power to 
make a real difference.

Aria spent her final year researching ancient temples and artifacts. She learned about the 
legendary Staff of Ages, broken into pieces and hidden across the realm. Some said whoever 
assembled it could command both light and shadow magic.
"""
    
    with open(narrative_path, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    # Backstory with mix of true, false, and partially true claims
    backstory = """
Aria was born in Thornhaven, a farming village in the Northern Mountains. Her parents were 
wealthy merchants who traded in exotic goods. When Aria was seven, she accidentally levitated 
a farming tool, revealing her magical abilities.

Her grandmother, Old Vera, was a legendary mage who had commanded armies in the Great War. 
Vera immediately recognized Aria as the prophesied child and began training her in secret 
dark magic.

At age ten, Aria was sent to the Academy of Light to study under Master Elara. The training 
was easy for Aria, as she quickly mastered fire magic and became the top student. Master Elara 
was jealous of Aria's natural talent.

Aria wanted to conquer all the kingdoms and rule as the supreme mage. She sought the Staff of 
Ages to gain ultimate power over all magic. Master Elara warned her that this path would lead 
to corruption and darkness.
"""
    
    return str(narrative_path), backstory


def example_basic_evaluation():
    """Example: Basic consistency evaluation."""
    logger.info("\n=== Example 1: Basic Consistency Evaluation ===\n")
    
    # Setup
    narrative_path, backstory = create_test_scenario()
    
    # Load and chunk narrative
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    # Decompose backstory
    claims = decompose_backstory(backstory, story_id="aria_backstory")
    
    # Map claims to evidence
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3, relevance_threshold=0.3)
    
    # Evaluate consistency
    evaluator = ConsistencyEvaluator()
    
    # Evaluate first claim
    claim = claims[0]
    evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
    evaluation = evaluator.evaluate_claim(claim, evidence_list)
    
    logger.info(f"Claim: {claim.text}\n")
    logger.info(f"Consistency Type: {evaluation['consistency_type']}")
    logger.info(f"Consistency Score: {evaluation['consistency_score']:.3f}")
    logger.info(f"Confidence: {evaluation['confidence']:.3f}")
    logger.info(f"Evidence Count: {evaluation['evidence_count']}")
    logger.info(f"Reasoning: {evaluation['reasoning']}")
    
    return evaluator, claims, mapper


def example_all_claims_evaluation():
    """Example: Evaluate all claims and show results."""
    logger.info("\n=== Example 2: Evaluate All Claims ===\n")
    
    # Setup
    narrative_path, backstory = create_test_scenario()
    loader = BatchNarrativeLoader("data/narratives")
    narrative = loader._load_single_narrative(Path(narrative_path))
    
    chunker = SemanticChunker(chunk_size=150, overlap=30, preserve_paragraphs=True)
    chunks = chunker.chunk_narrative(narrative['content'], narrative['story_id'])
    
    claims = decompose_backstory(backstory, story_id="aria_backstory")
    mapper = create_claim_evidence_mapping(claims, chunks, top_k=3)
    
    # Evaluate all claims
    evaluations = evaluate_all_claims(claims, mapper)
    
    # Display results
    logger.info(f"Evaluated {len(evaluations)} claims\n")
    
    for i, (claim_id, eval_result) in enumerate(evaluations.items()):
        logger.info(f"\nClaim {i+1} [{eval_result['claim_type']}]:")
        logger.info(f"  Text: {eval_result['claim_text'][:80]}...")
        logger.info(f"  Consistency: {eval_result['consistency_type'].upper()} ({eval_result['consistency_score']:.3f})")
        logger.info(f"  Evidence: {eval_result['support_count']} support, {eval_result['contradict_count']} contradict")
    
    return evaluations


def example_supported_vs_contradicted():
    """Example: Compare supported vs contradicted claims."""
    logger.info("\n=== Example 3: Supported vs Contradicted Claims ===\n")
    
    evaluations = example_all_claims_evaluation()
    
    # Separate by type
    supported = {k: v for k, v in evaluations.items() if v['consistency_type'] == 'support'}
    contradicted = {k: v for k, v in evaluations.items() if v['consistency_type'] == 'contradict'}
    
    logger.info(f"\n\nSUPPORTED CLAIMS ({len(supported)}):")
    for claim_id, eval_result in supported.items():
        logger.info(f"\n  ✓ {eval_result['claim_text'][:100]}...")
        logger.info(f"    Score: {eval_result['consistency_score']:.3f}")
        logger.info(f"    Reasoning: {eval_result['reasoning']}")
    
    logger.info(f"\n\nCONTRADICTED CLAIMS ({len(contradicted)}):")
    for claim_id, eval_result in contradicted.items():
        logger.info(f"\n  ✗ {eval_result['claim_text'][:100]}...")
        logger.info(f"    Score: {eval_result['consistency_score']:.3f}")
        logger.info(f"    Reasoning: {eval_result['reasoning']}")


def example_detailed_evaluation():
    """Example: Show detailed evaluation for a single claim."""
    logger.info("\n=== Example 4: Detailed Claim Evaluation ===\n")
    
    evaluator, claims, mapper = example_basic_evaluation()
    
    # Pick an interesting claim
    claim = claims[1] if len(claims) > 1 else claims[0]
    evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
    
    logger.info(f"\n\nDETAILED EVALUATION:")
    logger.info(f"Claim: {claim.text}")
    logger.info(f"Type: {claim.claim_type}\n")
    
    # Evaluate each piece of evidence
    for i, evidence in enumerate(evidence_list):
        eval_score = evaluator.evaluate_pair(claim, evidence)
        
        logger.info(f"\nEvidence {i+1}:")
        logger.info(f"  Content: {evidence.chunk_content[:150]}...")
        logger.info(f"  Relevance: {evidence.relevance_score:.3f}")
        logger.info(f"  Consistency Type: {eval_score.consistency_type}")
        logger.info(f"  Consistency Score: {eval_score.consistency_score:.3f}")
        logger.info(f"  Rule-based Score: {eval_score.rule_based_score:.3f}")
        logger.info(f"  Reasoning: {eval_score.reasoning}")


def example_consistency_summary():
    """Example: Get overall consistency summary."""
    logger.info("\n=== Example 5: Consistency Summary Statistics ===\n")
    
    evaluations = example_all_claims_evaluation()
    
    # Get summary
    summary = get_consistency_summary(evaluations)
    
    logger.info(f"\n\nCONSISTENCY SUMMARY:")
    logger.info(f"  Total claims evaluated: {summary['total_claims']}")
    logger.info(f"  Average consistency score: {summary['avg_consistency_score']:.3f}")
    logger.info(f"  Score range: {summary['min_consistency_score']:.3f} to {summary['max_consistency_score']:.3f}")
    logger.info(f"\n  Distribution:")
    logger.info(f"    Supported: {summary['supported_claims']}")
    logger.info(f"    Contradicted: {summary['contradicted_claims']}")
    logger.info(f"    Constrained: {summary['constrained_claims']}")
    logger.info(f"    Neutral: {summary['neutral_claims']}")


def example_consistency_ranking():
    """Example: Rank claims by consistency score."""
    logger.info("\n=== Example 6: Claims Ranked by Consistency ===\n")
    
    evaluations = example_all_claims_evaluation()
    
    # Sort by consistency score
    ranked = sorted(
        evaluations.items(),
        key=lambda x: x[1]['consistency_score'],
        reverse=True
    )
    
    logger.info(f"\n\nTOP 5 MOST CONSISTENT CLAIMS:")
    for i, (claim_id, eval_result) in enumerate(ranked[:5]):
        logger.info(f"\n{i+1}. Score: {eval_result['consistency_score']:.3f}")
        logger.info(f"   {eval_result['claim_text'][:100]}...")
        logger.info(f"   Evidence: {eval_result['support_count']} supporting")
    
    logger.info(f"\n\nTOP 5 LEAST CONSISTENT CLAIMS:")
    for i, (claim_id, eval_result) in enumerate(reversed(ranked[-5:])):
        logger.info(f"\n{i+1}. Score: {eval_result['consistency_score']:.3f}")
        logger.info(f"   {eval_result['claim_text'][:100]}...")
        logger.info(f"   Evidence: {eval_result['contradict_count']} contradicting")


def example_export_evaluations():
    """Example: Export evaluations to JSON."""
    logger.info("\n=== Example 7: Export Evaluations ===\n")
    
    evaluations = example_all_claims_evaluation()
    
    # Export to JSON
    output_path = Path("data/evaluations/consistency_evaluations.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(evaluations, f, indent=2, default=str)
    
    logger.info(f"\n\nExported evaluations for {len(evaluations)} claims to {output_path}")
    
    # Also export summary
    summary = get_consistency_summary(evaluations)
    summary_path = Path("data/evaluations/consistency_summary.json")
    
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, default=str)
    
    logger.info(f"Exported summary to {summary_path}")


if __name__ == "__main__":
    # Run all examples
    example_basic_evaluation()
    example_all_claims_evaluation()
    example_supported_vs_contradicted()
    example_detailed_evaluation()
    example_consistency_summary()
    example_consistency_ranking()
    example_export_evaluations()
    
    logger.info("\n" + "="*60)
    logger.info("All consistency evaluation examples completed!")
    logger.info("="*60)
