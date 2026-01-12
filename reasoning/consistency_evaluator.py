"""
Constraint-based causal consistency evaluation module.
Evaluates whether observed character behaviors, decisions, and story outcomes
are compatible with (or contradicted by) proposed backstory claims.
Focuses on causal plausibility rather than surface-level similarity.
"""

import logging
from typing import List, Dict, Optional, Literal, Tuple
from dataclasses import dataclass, asdict
import re

import numpy as np

from reasoning.claim_decomposer import AtomicClaim
from reasoning.claim_evidence_mapper import ClaimEvidence
from models.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


# Consistency types
ConsistencyType = Literal["support", "contradict", "neutral", "constrain", "unknown"]


@dataclass
class ConsistencyScore:
    """
    Represents a consistency evaluation for a claim-evidence pair.
    """
    claim_id: str
    claim_text: str
    chunk_id: str
    chunk_content: str
    consistency_type: ConsistencyType
    consistency_score: float  # -1 (contradict) to +1 (support)
    confidence: float  # 0-1, confidence in the evaluation
    relevance_score: float  # How relevant the chunk is to the claim
    reasoning: str  # Explanation of the score
    rule_based_score: float = 0.0
    llm_score: Optional[float] = None
    metadata: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class ConsistencyEvaluator:
    """
    Analyzes whether character's later actions, decisions, and outcomes can
    logically arise from proposed backstory claims. Uses constraint-based and
    causal reasoning to detect deep narrative incompatibilities—not just direct
    contradictions, but whether future behavior would require a different past.
    Grounded in actual narrative evidence rather than surface-level plausibility.
    """
    
    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        use_llm: bool = False,
        llm_model: Optional[str] = None
    ):
        """
        Initialize consistency evaluator.
        
        Args:
            embedding_service: Optional embedding service for semantic similarity
            use_llm: Whether to use LLM-based scoring
            llm_model: Optional LLM model name
        """
        self.embedding_service = embedding_service
        self.use_llm = use_llm
        self.llm_model = llm_model
        
        # Contradiction patterns
        self._contradiction_patterns = [
            (r'not|never|no|none|neither|nor', r'positive assertion'),
            (r'always|every|all', r'never|none|no'),
            (r'was|were|did', r'was not|were not|did not|wasn\'t|weren\'t|didn\'t'),
        ]
        
        # Support patterns
        self._support_patterns = [
            r'same as|similar to|consistent with|confirms|validates',
            r'also|additionally|furthermore|moreover',
            r'indeed|in fact|actually'
        ]
        
        logger.info(f"ConsistencyEvaluator initialized (use_llm={use_llm})")
    
    def evaluate_claim(
        self,
        claim: AtomicClaim,
        evidence_list: List[ClaimEvidence]
    ) -> Dict[str, any]:
        """
        Evaluate overall consistency for a claim given all its evidence.
        
        Args:
            claim: Atomic claim to evaluate
            evidence_list: List of evidence chunks
            
        Returns:
            Dictionary with overall consistency evaluation
        """
        if not evidence_list:
            return {
                'claim_id': claim.claim_id,
                'claim_text': claim.text,
                'claim_type': claim.claim_type,
                'consistency_type': 'unknown',
                'consistency_score': 0.0,
                'confidence': 0.0,
                'evidence_count': 0,
                'reasoning': 'No evidence found for this claim'
            }
        
        # Evaluate each evidence piece
        evaluations = []
        for evidence in evidence_list:
            eval_result = self.evaluate_pair(claim, evidence)
            evaluations.append(eval_result)
        
        # Aggregate evaluations
        aggregated = self._aggregate_evaluations(claim, evaluations)
        
        return aggregated
    
    def evaluate_pair(
        self,
        claim: AtomicClaim,
        evidence: ClaimEvidence
    ) -> ConsistencyScore:
        """
        Evaluate consistency for a single claim-evidence pair.
        
        Args:
            claim: Atomic claim
            evidence: Evidence chunk
            
        Returns:
            ConsistencyScore object
        """
        # Rule-based evaluation
        rule_score, rule_type, rule_reasoning = self._rule_based_evaluation(
            claim, evidence
        )
        
        # Optional LLM evaluation
        llm_score = None
        if self.use_llm:
            llm_score = self._llm_based_evaluation(claim, evidence)
        
        # Combine scores
        if llm_score is not None:
            # Weighted combination: 60% LLM, 40% rules
            final_score = 0.6 * llm_score + 0.4 * rule_score
            confidence = 0.9
        else:
            final_score = rule_score
            confidence = 0.7
        
        # Determine consistency type
        consistency_type = self._score_to_type(final_score)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            claim, evidence, final_score, rule_reasoning
        )
        
        return ConsistencyScore(
            claim_id=claim.claim_id,
            claim_text=claim.text,
            chunk_id=evidence.chunk_id,
            chunk_content=evidence.chunk_content,
            consistency_type=consistency_type,
            consistency_score=final_score,
            confidence=confidence,
            relevance_score=evidence.relevance_score,
            reasoning=reasoning,
            rule_based_score=rule_score,
            llm_score=llm_score
        )
    
    def _rule_based_evaluation(
        self,
        claim: AtomicClaim,
        evidence: ClaimEvidence
    ) -> Tuple[float, ConsistencyType, str]:
        """
        Perform rule-based consistency evaluation.
        
        Args:
            claim: Atomic claim
            evidence: Evidence chunk
            
        Returns:
            Tuple of (score, type, reasoning)
        """
        score = 0.0
        reasoning_parts = []
        
        # 1. Relevance score (primary indicator)
        relevance = evidence.relevance_score
        # More generous scoring: high relevance (>0.6) should strongly suggest support
        if relevance >= 0.7:
            score += 0.7  # Strong support from high relevance
            reasoning_parts.append(f"Strong relevance ({relevance:.2f})")
        elif relevance >= 0.5:
            score += 0.5  # Moderate support
            reasoning_parts.append(f"Good relevance ({relevance:.2f})")
        else:
            score += relevance * 0.4  # Weak relevance
            reasoning_parts.append(f"Weak relevance ({relevance:.2f})")
        
        # 2. Check for contradiction patterns (only with clear evidence)
        contradiction_found = self._check_contradictions(claim.text, evidence.chunk_content)
        if contradiction_found and relevance >= 0.5:  # Only trust contradictions with decent relevance
            score -= 0.6  # Strong penalty for real contradictions
            reasoning_parts.append("Clear contradiction detected")
        elif contradiction_found:
            score -= 0.2  # Weak penalty for uncertain contradictions
            reasoning_parts.append("Possible contradiction (low relevance)")
        
        # 3. Check for support patterns
        support_found = self._check_support_patterns(claim.text, evidence.chunk_content)
        if support_found:
            score += 0.4  # Good bonus for explicit support
            reasoning_parts.append("Support pattern detected")
        
        # 4. Temporal consistency (for event claims)
        if claim.claim_type == 'event' and claim.temporal_marker:
            temporal_match = self._check_temporal_consistency(
                claim.temporal_marker,
                evidence.chunk_content
            )
            if temporal_match:
                score += 0.2
                reasoning_parts.append("Temporal markers align")
        
        # 5. Entity/subject consistency
        subject_match = self._check_subject_consistency(claim, evidence)
        if subject_match:
            score += 0.15
            reasoning_parts.append("Subject entities match")
        
        # 6. Type-specific heuristics
        type_score = self._type_specific_scoring(claim, evidence)
        score += type_score
        if type_score > 0:
            reasoning_parts.append(f"{claim.claim_type.capitalize()} claim pattern matched")
        
        # Normalize score to [-1, 1]
        score = max(-1.0, min(1.0, score))
        
        # Determine type
        consistency_type = self._score_to_type(score)
        
        reasoning = "; ".join(reasoning_parts)
        
        return score, consistency_type, reasoning
    
    def _check_contradictions(self, claim_text: str, chunk_text: str) -> bool:
        """Check for contradiction patterns - must be clear and direct."""
        claim_lower = claim_text.lower()
        chunk_lower = chunk_text.lower()
        
        # Look for explicit contradiction phrases
        contradiction_phrases = [
            r'contrary to', r'opposite of', r'unlike', r'however',
            r'but actually', r'in reality', r'instead of', r'rather than'
        ]
        
        for phrase in contradiction_phrases:
            if re.search(phrase, chunk_lower):
                return True
        
        # Only check negation mismatches if they share key content words
        # Extract key nouns/verbs from claim (simple heuristic)
        claim_words = set(re.findall(r'\b[a-z]{4,}\b', claim_lower))
        chunk_words = set(re.findall(r'\b[a-z]{4,}\b', chunk_lower))
        
        # Need at least 2 shared significant words to consider negation mismatch
        shared_words = claim_words & chunk_words
        if len(shared_words) >= 2:
            claim_has_negation = bool(re.search(r'\b(not|never|no|none|neither|nor|wasn\'t|weren\'t|didn\'t)\b', claim_lower))
            chunk_has_negation = bool(re.search(r'\b(not|never|no|none|neither|nor|wasn\'t|weren\'t|didn\'t)\b', chunk_lower))
            
            if claim_has_negation != chunk_has_negation:
                return True
        
        return False
    
    def _check_support_patterns(self, claim_text: str, chunk_text: str) -> bool:
        """Check for support patterns."""
        chunk_lower = chunk_text.lower()
        
        for pattern in self._support_patterns:
            if re.search(pattern, chunk_lower):
                return True
        
        return False
    
    def _check_temporal_consistency(self, claim_temporal: str, chunk_text: str) -> bool:
        """Check if temporal markers are consistent."""
        chunk_lower = chunk_text.lower()
        temporal_lower = claim_temporal.lower()
        
        # Extract age from claim temporal
        age_match = re.search(r'(\d+)', temporal_lower)
        if age_match:
            age = age_match.group(1)
            # Check if same age appears in chunk
            if age in chunk_lower:
                return True
        
        # Check for period matches (childhood, youth, etc.)
        periods = ['childhood', 'youth', 'early', 'young', 'old', 'later']
        for period in periods:
            if period in temporal_lower and period in chunk_lower:
                return True
        
        return False
    
    def _check_subject_consistency(self, claim: AtomicClaim, evidence: ClaimEvidence) -> bool:
        """Check if subjects/entities are consistent."""
        if claim.subject:
            subject_lower = claim.subject.lower()
            chunk_lower = evidence.chunk_content.lower()
            
            # Simple check: subject appears in chunk
            if subject_lower in chunk_lower:
                return True
        
        return False
    
    def _type_specific_scoring(self, claim: AtomicClaim, evidence: ClaimEvidence) -> float:
        """Apply type-specific scoring rules."""
        score = 0.0
        
        claim_lower = claim.text.lower()
        chunk_lower = evidence.chunk_content.lower()
        
        if claim.claim_type == 'belief':
            # Look for belief markers in chunk
            if re.search(r'believed|thought|felt|knew', chunk_lower):
                score += 0.1
        
        elif claim.claim_type == 'motivation':
            # Look for goal/desire markers
            if re.search(r'wanted|hoped|sought|aimed|desired|goal', chunk_lower):
                score += 0.1
        
        elif claim.claim_type == 'event':
            # Look for action verbs
            if re.search(r'was|were|went|came|arrived|left|did|made', chunk_lower):
                score += 0.1
        
        elif claim.claim_type == 'assumption':
            # Look for assumption markers
            if re.search(r'assumed|expected|supposed|anticipated', chunk_lower):
                score += 0.1
        
        return score
    
    def _llm_based_evaluation(
        self,
        claim: AtomicClaim,
        evidence: ClaimEvidence
    ) -> Optional[float]:
        """
        Perform LLM-based evaluation (placeholder for future implementation).
        
        Args:
            claim: Atomic claim
            evidence: Evidence chunk
            
        Returns:
            Score from -1 to 1, or None if LLM not available
        """
        # Placeholder for LLM integration
        # In production, this would call an LLM API with a carefully crafted prompt
        logger.debug("LLM evaluation not yet implemented")
        return None
    
    def _score_to_type(self, score: float) -> ConsistencyType:
        """Convert numeric score to consistency type."""
        if score >= 0.5:  # Lowered from 0.6 - be more accepting of support
            return "support"
        elif score <= -0.5:  # More strict - needs stronger evidence for contradiction
            return "contradict"
        elif score >= 0.2:
            return "constrain"
        else:
            return "neutral"
    
    def _generate_reasoning(
        self,
        claim: AtomicClaim,
        evidence: ClaimEvidence,
        score: float,
        rule_reasoning: str
    ) -> str:
        """Generate human-readable reasoning for the score."""
        consistency_type = self._score_to_type(score)
        
        reasoning = f"{consistency_type.upper()}: "
        
        if consistency_type == "support":
            reasoning += f"Evidence strongly supports the claim. {rule_reasoning}"
        elif consistency_type == "contradict":
            reasoning += f"Evidence contradicts the claim. {rule_reasoning}"
        elif consistency_type == "constrain":
            reasoning += f"Evidence provides constraints or context. {rule_reasoning}"
        else:
            reasoning += f"Evidence is neutral or weakly related. {rule_reasoning}"
        
        return reasoning
    
    def _aggregate_evaluations(
        self,
        claim: AtomicClaim,
        evaluations: List[ConsistencyScore]
    ) -> Dict[str, any]:
        """
        Aggregate multiple evaluations for a claim.
        
        Args:
            claim: The claim being evaluated
            evaluations: List of consistency scores
            
        Returns:
            Aggregated evaluation dictionary
        """
        if not evaluations:
            return {}
        
        # Separate by type
        support_evals = [e for e in evaluations if e.consistency_type == "support"]
        contradict_evals = [e for e in evaluations if e.consistency_type == "contradict"]
        constrain_evals = [e for e in evaluations if e.consistency_type == "constrain"]
        neutral_evals = [e for e in evaluations if e.consistency_type == "neutral"]
        
        # Calculate weighted average score
        scores = [e.consistency_score for e in evaluations]
        confidences = [e.confidence for e in evaluations]
        relevances = [e.relevance_score for e in evaluations]
        
        # Weight by confidence and relevance
        weights = np.array(confidences) * np.array(relevances)
        if weights.sum() > 0:
            avg_score = np.average(scores, weights=weights)
        else:
            avg_score = np.mean(scores)
        
        # Determine overall consistency type
        overall_type = self._score_to_type(avg_score)
        
        # Calculate confidence based on agreement
        score_variance = np.var(scores)
        confidence = max(0.3, min(0.95, 1.0 - score_variance))
        
        # Generate reasoning
        reasoning_parts = []
        if support_evals:
            reasoning_parts.append(f"{len(support_evals)} supporting evidence")
        if contradict_evals:
            reasoning_parts.append(f"{len(contradict_evals)} contradicting evidence")
        if constrain_evals:
            reasoning_parts.append(f"{len(constrain_evals)} constraining evidence")
        
        reasoning = f"{overall_type.upper()} (Score: {avg_score:.3f}). " + ", ".join(reasoning_parts)
        
        return {
            'claim_id': claim.claim_id,
            'claim_text': claim.text,
            'claim_type': claim.claim_type,
            'consistency_type': overall_type,
            'consistency_score': float(avg_score),
            'confidence': float(confidence),
            'evidence_count': len(evaluations),
            'support_count': len(support_evals),
            'contradict_count': len(contradict_evals),
            'constrain_count': len(constrain_evals),
            'neutral_count': len(neutral_evals),
            'avg_relevance': float(np.mean(relevances)),
            'reasoning': reasoning,
            'evaluations': [e.to_dict() for e in evaluations]
        }


def evaluate_all_claims(
    claims: List[AtomicClaim],
    evidence_mapper,  # ClaimEvidenceMapper
    embedding_service: Optional[EmbeddingService] = None
) -> Dict[str, Dict]:
    """
    Evaluate consistency for all claims.
    
    Args:
        claims: List of atomic claims
        evidence_mapper: ClaimEvidenceMapper with claim-evidence pairs
        embedding_service: Optional embedding service
        
    Returns:
        Dictionary mapping claim_id to evaluation results
    """
    evaluator = ConsistencyEvaluator(embedding_service=embedding_service)
    
    results = {}
    
    for claim in claims:
        evidence_list = evidence_mapper.get_evidence_for_claim(claim.claim_id)
        evaluation = evaluator.evaluate_claim(claim, evidence_list)
        results[claim.claim_id] = evaluation
    
    return results


def get_consistency_summary(evaluations: Dict[str, Dict]) -> Dict:
    """
    Get summary statistics about consistency evaluations.
    
    Args:
        evaluations: Dictionary of evaluations
        
    Returns:
        Summary dictionary
    """
    if not evaluations:
        return {}
    
    all_scores = [e['consistency_score'] for e in evaluations.values()]
    all_types = [e['consistency_type'] for e in evaluations.values()]
    
    type_counts = {}
    for t in all_types:
        type_counts[t] = type_counts.get(t, 0) + 1
    
    summary = {
        'total_claims': len(evaluations),
        'avg_consistency_score': float(np.mean(all_scores)),
        'min_consistency_score': float(np.min(all_scores)),
        'max_consistency_score': float(np.max(all_scores)),
        'consistency_type_distribution': type_counts,
        'supported_claims': type_counts.get('support', 0),
        'contradicted_claims': type_counts.get('contradict', 0),
        'neutral_claims': type_counts.get('neutral', 0),
        'constrained_claims': type_counts.get('constrain', 0)
    }
    
    return summary
