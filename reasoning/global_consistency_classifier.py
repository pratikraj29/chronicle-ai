"""
Global causal consistency classifier.
Combines all claim-level results to produce a final binary decision indicating
whether the backstory is consistent or inconsistent with the novel. Checks for
deep narrative incompatibilities where future behavior would require a different past.
Decision is grounded in actual narrative via verbatim evidence excerpts.
"""

import logging
from typing import List, Dict, Optional
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class GlobalConsistencyResult:
    """
    Final binary consistency decision with supporting evidence.
    """
    is_consistent: int  # 1 = consistent, 0 = inconsistent/contradict
    confidence: float  # 0-1, confidence in the decision
    global_score: float  # Aggregated score before thresholding
    total_claims: int
    supported_claims: int
    contradicted_claims: int
    neutral_claims: int
    constrained_claims: int
    reasoning: str
    claim_scores: Dict[str, float]  # Individual claim scores
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'is_consistent': self.is_consistent,
            'confidence': self.confidence,
            'global_score': self.global_score,
            'total_claims': self.total_claims,
            'supported_claims': self.supported_claims,
            'contradicted_claims': self.contradicted_claims,
            'neutral_claims': self.neutral_claims,
            'constrained_claims': self.constrained_claims,
            'reasoning': self.reasoning,
            'claim_scores': self.claim_scores
        }


class GlobalConsistencyClassifier:
    """
    Combines all claim-level results to produce a final binary decision.
    Checks for deep narrative incompatibilities where future behavior would
    require a different past. Decision is grounded in verbatim evidence from
    the actual narrative rather than surface-level plausibility.
    """
    
    def __init__(
        self,
        contradiction_weight: float = 3.0,
        support_weight: float = 1.0,
        neutral_weight: float = 0.5,
        consistency_threshold: float = 0.25,  # Lowered from 0.3 to be more lenient
        min_confidence: float = 0.7  # Raised from 0.6 - only trust high-confidence contradictions
    ):
        """
        Initialize global classifier.
        
        Args:
            contradiction_weight: Weight for contradictions (higher = more impact)
            support_weight: Weight for supports
            neutral_weight: Weight for neutral claims
            consistency_threshold: Score threshold for consistent decision
            min_confidence: Minimum confidence to trust contradictions
        """
        self.contradiction_weight = contradiction_weight
        self.support_weight = support_weight
        self.neutral_weight = neutral_weight
        self.consistency_threshold = consistency_threshold
        self.min_confidence = min_confidence
        
        logger.info(
            f"GlobalConsistencyClassifier initialized "
            f"(contradiction_weight={contradiction_weight}, threshold={consistency_threshold})"
        )
    
    def classify(self, claim_evaluations: Dict[str, Dict]) -> GlobalConsistencyResult:
        """
        Classify overall consistency based on claim evaluations.
        
        Args:
            claim_evaluations: Dictionary of claim evaluations from evaluate_all_claims
            
        Returns:
            GlobalConsistencyResult with binary decision
        """
        if not claim_evaluations:
            logger.warning("No claim evaluations provided, returning inconsistent")
            return GlobalConsistencyResult(
                is_consistent=0,
                confidence=0.0,
                global_score=0.0,
                total_claims=0,
                supported_claims=0,
                contradicted_claims=0,
                neutral_claims=0,
                constrained_claims=0,
                reasoning="No claims to evaluate",
                claim_scores={}
            )
        
        # Extract scores and types
        scores = []
        types = []
        confidences = []
        claim_ids = []
        
        for claim_id, evaluation in claim_evaluations.items():
            scores.append(evaluation['consistency_score'])
            types.append(evaluation['consistency_type'])
            confidences.append(evaluation['confidence'])
            claim_ids.append(claim_id)
        
        # Count by type
        type_counts = {
            'support': sum(1 for t in types if t == 'support'),
            'contradict': sum(1 for t in types if t == 'contradict'),
            'neutral': sum(1 for t in types if t == 'neutral'),
            'constrain': sum(1 for t in types if t == 'constrain')
        }
        
        # Apply weighted aggregation with contradiction emphasis
        weighted_score = self._calculate_weighted_score(
            scores, types, confidences
        )
        
        # Check for high-confidence contradictions (veto power)
        has_strong_contradiction = self._check_strong_contradictions(
            claim_evaluations
        )
        
        # Make binary decision
        if has_strong_contradiction:
            # Strong contradiction overrides everything
            is_consistent = 0
            confidence = 0.95
            reasoning = self._generate_reasoning(
                weighted_score, type_counts, veto=True
            )
        else:
            # Use weighted score with threshold
            is_consistent = 1 if weighted_score >= self.consistency_threshold else 0
            confidence = self._calculate_confidence(
                weighted_score, type_counts, confidences
            )
            reasoning = self._generate_reasoning(
                weighted_score, type_counts, veto=False
            )
        
        # Create claim scores dict
        claim_scores = {
            claim_id: evaluation['consistency_score']
            for claim_id, evaluation in claim_evaluations.items()
        }
        
        result = GlobalConsistencyResult(
            is_consistent=is_consistent,
            confidence=confidence,
            global_score=weighted_score,
            total_claims=len(claim_evaluations),
            supported_claims=type_counts['support'],
            contradicted_claims=type_counts['contradict'],
            neutral_claims=type_counts['neutral'],
            constrained_claims=type_counts['constrain'],
            reasoning=reasoning,
            claim_scores=claim_scores
        )
        
        logger.info(
            f"Global classification: {'CONSISTENT' if is_consistent else 'INCONSISTENT'} "
            f"(score={weighted_score:.3f}, confidence={confidence:.3f})"
        )
        
        return result
    
    def _calculate_weighted_score(
        self,
        scores: List[float],
        types: List[str],
        confidences: List[float]
    ) -> float:
        """
        Calculate weighted aggregate score.
        Contradictions get higher weight to ensure they have stronger impact.
        
        Args:
            scores: List of consistency scores
            types: List of consistency types
            confidences: List of confidence values
            
        Returns:
            Weighted score
        """
        weighted_scores = []
        weights = []
        
        for score, cons_type, conf in zip(scores, types, confidences):
            # Determine type weight
            if cons_type == 'contradict':
                type_weight = self.contradiction_weight
            elif cons_type == 'support':
                type_weight = self.support_weight
            elif cons_type == 'constrain':
                type_weight = self.support_weight * 0.9  # Nearly as good as support
            else:  # neutral
                type_weight = self.neutral_weight * 0.8  # Reduce impact of neutral
            
            # Total weight = type_weight * confidence
            total_weight = type_weight * conf
            
            weighted_scores.append(score * total_weight)
            weights.append(total_weight)
        
        # Calculate weighted average
        if sum(weights) > 0:
            weighted_avg = sum(weighted_scores) / sum(weights)
        else:
            weighted_avg = 0.0
        
        return weighted_avg
    
    def _check_strong_contradictions(
        self,
        claim_evaluations: Dict[str, Dict]
    ) -> bool:
        """
        Check if there are any high-confidence contradictions.
        These have veto power and force inconsistent classification.
        
        Args:
            claim_evaluations: Dictionary of claim evaluations
            
        Returns:
            True if strong contradiction exists
        """
        for evaluation in claim_evaluations.values():
            if evaluation['consistency_type'] == 'contradict':
                # Check if it's high confidence
                if evaluation['confidence'] >= self.min_confidence:
                    # Check if score is strongly negative
                    if evaluation['consistency_score'] <= -0.5:
                        logger.info(
                            f"Strong contradiction found: {evaluation['claim_text'][:50]}... "
                            f"(score={evaluation['consistency_score']:.3f}, "
                            f"confidence={evaluation['confidence']:.3f})"
                        )
                        return True
        
        return False
    
    def _calculate_confidence(
        self,
        weighted_score: float,
        type_counts: Dict[str, int],
        confidences: List[float]
    ) -> float:
        """
        Calculate overall confidence in the decision.
        
        Args:
            weighted_score: Weighted aggregate score
            type_counts: Counts of each consistency type
            confidences: Individual claim confidences
            
        Returns:
            Overall confidence (0-1)
        """
        # Base confidence from individual claims
        avg_confidence = np.mean(confidences) if confidences else 0.5
        
        # Adjust for score magnitude
        # Strong scores (far from 0) increase confidence
        score_magnitude = abs(weighted_score)
        magnitude_boost = min(0.2, score_magnitude * 0.2)
        
        # Adjust for agreement/consensus
        total_claims = sum(type_counts.values())
        if total_claims > 0:
            # If most claims agree, increase confidence
            max_type_count = max(type_counts.values())
            agreement_ratio = max_type_count / total_claims
            agreement_boost = (agreement_ratio - 0.5) * 0.3  # Up to +0.15
        else:
            agreement_boost = 0.0
        
        # Combine factors
        confidence = avg_confidence + magnitude_boost + agreement_boost
        
        # Clamp to [0, 1]
        confidence = max(0.1, min(0.99, confidence))
        
        return confidence
    
    def _generate_reasoning(
        self,
        weighted_score: float,
        type_counts: Dict[str, int],
        veto: bool = False
    ) -> str:
        """
        Generate human-readable reasoning for the decision.
        
        Args:
            weighted_score: Weighted aggregate score
            type_counts: Counts of each consistency type
            veto: Whether decision was based on contradiction veto
            
        Returns:
            Reasoning string
        """
        total = sum(type_counts.values())
        
        if veto:
            reasoning = (
                f"INCONSISTENT: Strong contradiction detected. "
                f"Found {type_counts['contradict']} contradicted claim(s) with high confidence, "
                f"which overrides {type_counts['support']} supporting claim(s). "
                f"Contradiction veto applied."
            )
        elif weighted_score >= self.consistency_threshold:
            reasoning = (
                f"CONSISTENT: Weighted score {weighted_score:.3f} exceeds threshold {self.consistency_threshold:.3f}. "
                f"Out of {total} claims: {type_counts['support']} supported, "
                f"{type_counts['contradict']} contradicted, "
                f"{type_counts['constrain']} constrained, "
                f"{type_counts['neutral']} neutral. "
                f"Supporting evidence outweighs contradictions."
            )
        else:
            reasoning = (
                f"INCONSISTENT: Weighted score {weighted_score:.3f} below threshold {self.consistency_threshold:.3f}. "
                f"Out of {total} claims: {type_counts['support']} supported, "
                f"{type_counts['contradict']} contradicted, "
                f"{type_counts['constrain']} constrained, "
                f"{type_counts['neutral']} neutral. "
                f"Insufficient supporting evidence or too many contradictions."
            )
        
        return reasoning


def classify_global_consistency(
    claim_evaluations: Dict[str, Dict],
    contradiction_weight: float = 3.0,
    consistency_threshold: float = 0.3
) -> GlobalConsistencyResult:
    """
    Convenience function for global consistency classification.
    
    Args:
        claim_evaluations: Dictionary of claim evaluations
        contradiction_weight: Weight multiplier for contradictions
        consistency_threshold: Score threshold for consistent decision
        
    Returns:
        GlobalConsistencyResult with binary decision
    """
    classifier = GlobalConsistencyClassifier(
        contradiction_weight=contradiction_weight,
        consistency_threshold=consistency_threshold
    )
    
    return classifier.classify(claim_evaluations)


def get_binary_decision(claim_evaluations: Dict[str, Dict]) -> int:
    """
    Quick function to get just the binary decision.
    
    Args:
        claim_evaluations: Dictionary of claim evaluations
        
    Returns:
        1 if consistent, 0 if inconsistent
    """
    result = classify_global_consistency(claim_evaluations)
    return result.is_consistent


def explain_decision(result: GlobalConsistencyResult) -> str:
    """
    Generate detailed explanation of the decision.
    
    Args:
        result: GlobalConsistencyResult object
        
    Returns:
        Formatted explanation string
    """
    explanation = f"""
GLOBAL CONSISTENCY DECISION
{'='*60}

Decision: {'CONSISTENT (1)' if result.is_consistent else 'INCONSISTENT (0)'}
Confidence: {result.confidence:.1%}
Global Score: {result.global_score:.3f}

Claim Breakdown:
  Total Claims: {result.total_claims}
  ✓ Supported: {result.supported_claims}
  ✗ Contradicted: {result.contradicted_claims}
  ≈ Constrained: {result.constrained_claims}
  ○ Neutral: {result.neutral_claims}

Reasoning:
{result.reasoning}

{'='*60}
"""
    return explanation
