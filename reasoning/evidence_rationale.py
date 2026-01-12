"""
Evidence rationale generator.
Selects strongest supporting or contradicting excerpts from narrative.
Generates concise, verbatim rationales limited to 1-2 lines.
"""

import logging
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

from reasoning.claim_decomposer import AtomicClaim
from reasoning.consistency_evaluator import ConsistencyScore

logger = logging.getLogger(__name__)


@dataclass
class EvidenceRationale:
    """
    Concise evidence rationale with verbatim excerpts.
    """
    claim_id: str
    claim_text: str
    rationale_type: str  # 'support' or 'contradict'
    excerpt: str  # Verbatim text from narrative (1-2 lines)
    source_chunk_id: str
    relevance_score: float
    consistency_score: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'claim_id': self.claim_id,
            'claim_text': self.claim_text,
            'rationale_type': self.rationale_type,
            'excerpt': self.excerpt,
            'source_chunk_id': self.source_chunk_id,
            'relevance_score': self.relevance_score,
            'consistency_score': self.consistency_score
        }
    
    def format(self) -> str:
        """Format as human-readable string."""
        symbol = "✓" if self.rationale_type == "support" else "✗"
        return f'{symbol} "{self.excerpt}" (score: {self.consistency_score:.2f})'


class EvidenceRationaleGenerator:
    """
    Generates concise evidence rationales from consistency evaluations.
    Extracts verbatim excerpts limited to 1-2 lines.
    """
    
    def __init__(
        self,
        max_excerpt_chars: int = 200,
        max_sentences: int = 2,
        prefer_complete_sentences: bool = True
    ):
        """
        Initialize rationale generator.
        
        Args:
            max_excerpt_chars: Maximum characters per excerpt
            max_sentences: Maximum sentences per excerpt
            prefer_complete_sentences: Whether to prefer complete sentences
        """
        self.max_excerpt_chars = max_excerpt_chars
        self.max_sentences = max_sentences
        self.prefer_complete_sentences = prefer_complete_sentences
        
        logger.info(
            f"EvidenceRationaleGenerator initialized "
            f"(max_chars={max_excerpt_chars}, max_sentences={max_sentences})"
        )
    
    def generate_rationale(
        self,
        claim: AtomicClaim,
        consistency_scores: List[ConsistencyScore]
    ) -> Optional[EvidenceRationale]:
        """
        Generate single best rationale for a claim.
        
        Args:
            claim: Atomic claim
            consistency_scores: List of consistency scores for this claim
            
        Returns:
            Best evidence rationale or None
        """
        if not consistency_scores:
            return None
        
        # Find strongest evidence (highest absolute consistency score)
        strongest = max(
            consistency_scores,
            key=lambda x: abs(x.consistency_score)
        )
        
        # Determine rationale type
        rationale_type = 'support' if strongest.consistency_score > 0 else 'contradict'
        
        # Extract best excerpt from chunk
        excerpt = self._extract_best_excerpt(
            claim,
            strongest.chunk_content
        )
        
        return EvidenceRationale(
            claim_id=claim.claim_id,
            claim_text=claim.text,
            rationale_type=rationale_type,
            excerpt=excerpt,
            source_chunk_id=strongest.chunk_id,
            relevance_score=strongest.relevance_score,
            consistency_score=strongest.consistency_score
        )
    
    def generate_all_rationales(
        self,
        claims: List[AtomicClaim],
        claim_evaluations: Dict[str, Dict]
    ) -> Dict[str, EvidenceRationale]:
        """
        Generate rationales for all claims.
        
        Args:
            claims: List of atomic claims
            claim_evaluations: Dictionary of claim evaluations
            
        Returns:
            Dictionary mapping claim_id to rationale
        """
        rationales = {}
        
        for claim in claims:
            evaluation = claim_evaluations.get(claim.claim_id)
            if not evaluation or not evaluation.get('evaluations'):
                continue
            
            # Convert evaluation dicts back to ConsistencyScore objects
            consistency_scores = []
            for eval_dict in evaluation['evaluations']:
                score = ConsistencyScore(
                    claim_id=eval_dict['claim_id'],
                    claim_text=eval_dict['claim_text'],
                    chunk_id=eval_dict['chunk_id'],
                    chunk_content=eval_dict['chunk_content'],
                    consistency_type=eval_dict['consistency_type'],
                    consistency_score=eval_dict['consistency_score'],
                    confidence=eval_dict['confidence'],
                    relevance_score=eval_dict['relevance_score'],
                    reasoning=eval_dict['reasoning'],
                    rule_based_score=eval_dict.get('rule_based_score', 0.0),
                    llm_score=eval_dict.get('llm_score')
                )
                consistency_scores.append(score)
            
            rationale = self.generate_rationale(claim, consistency_scores)
            if rationale:
                rationales[claim.claim_id] = rationale
        
        logger.info(f"Generated {len(rationales)} evidence rationales")
        return rationales
    
    def _extract_best_excerpt(
        self,
        claim: AtomicClaim,
        chunk_content: str
    ) -> str:
        """
        Extract best verbatim excerpt from chunk.
        
        Args:
            claim: Atomic claim
            chunk_content: Full chunk text
            
        Returns:
            Verbatim excerpt (1-2 lines)
        """
        # Split into sentences
        sentences = self._split_into_sentences(chunk_content)
        
        if not sentences:
            # Fallback: truncate chunk
            return self._truncate_text(chunk_content)
        
        # Find most relevant sentences based on keyword overlap
        scored_sentences = self._score_sentences(claim, sentences)
        
        # Select top sentences up to limits
        selected = self._select_sentences(scored_sentences)
        
        # Join and clean
        excerpt = ' '.join(selected)
        
        # Final truncation if needed
        if len(excerpt) > self.max_excerpt_chars:
            excerpt = self._truncate_text(excerpt)
        
        return excerpt
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def _score_sentences(
        self,
        claim: AtomicClaim,
        sentences: List[str]
    ) -> List[Tuple[str, float]]:
        """
        Score sentences by relevance to claim.
        
        Args:
            claim: Atomic claim
            sentences: List of sentences
            
        Returns:
            List of (sentence, score) tuples
        """
        # Extract keywords from claim
        keywords = self._extract_keywords(claim)
        
        scored = []
        for sentence in sentences:
            score = self._calculate_keyword_overlap(keywords, sentence)
            scored.append((sentence, score))
        
        # Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored
    
    def _extract_keywords(self, claim: AtomicClaim) -> List[str]:
        """Extract important keywords from claim."""
        keywords = []
        
        # Add structured components
        if claim.subject:
            keywords.extend(claim.subject.lower().split())
        if claim.predicate:
            keywords.extend(claim.predicate.lower().split())
        if claim.object:
            keywords.extend(claim.object.lower().split())
        
        # Add words from claim text (excluding common words)
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is', 'was', 'were', 'be', 'been', 'being'}
        claim_words = [w.lower() for w in re.findall(r'\b\w+\b', claim.text)]
        keywords.extend([w for w in claim_words if w not in stopwords and len(w) > 2])
        
        return list(set(keywords))  # Remove duplicates
    
    def _calculate_keyword_overlap(self, keywords: List[str], sentence: str) -> float:
        """Calculate keyword overlap score."""
        sentence_lower = sentence.lower()
        matches = sum(1 for keyword in keywords if keyword in sentence_lower)
        return matches / len(keywords) if keywords else 0.0
    
    def _select_sentences(
        self,
        scored_sentences: List[Tuple[str, float]]
    ) -> List[str]:
        """
        Select best sentences up to limits.
        
        Args:
            scored_sentences: List of (sentence, score) tuples sorted by score
            
        Returns:
            List of selected sentences
        """
        selected = []
        total_chars = 0
        
        for sentence, score in scored_sentences:
            if len(selected) >= self.max_sentences:
                break
            
            if total_chars + len(sentence) > self.max_excerpt_chars:
                # Check if we can fit with truncation
                if not selected:
                    # Take at least one sentence, even if truncated
                    selected.append(sentence)
                break
            
            selected.append(sentence)
            total_chars += len(sentence) + 1  # +1 for space
        
        return selected
    
    def _truncate_text(self, text: str) -> str:
        """Truncate text to max length, preserving words."""
        if len(text) <= self.max_excerpt_chars:
            return text
        
        # Truncate at word boundary
        truncated = text[:self.max_excerpt_chars]
        last_space = truncated.rfind(' ')
        
        if last_space > self.max_excerpt_chars * 0.7:  # At least 70% preserved
            truncated = truncated[:last_space]
        
        return truncated + '...'


def generate_evidence_rationales(
    claims: List[AtomicClaim],
    claim_evaluations: Dict[str, Dict],
    max_excerpt_chars: int = 200
) -> Dict[str, EvidenceRationale]:
    """
    Convenience function to generate rationales for all claims.
    
    Args:
        claims: List of atomic claims
        claim_evaluations: Dictionary of claim evaluations
        max_excerpt_chars: Maximum characters per excerpt
        
    Returns:
        Dictionary mapping claim_id to rationale
    """
    generator = EvidenceRationaleGenerator(max_excerpt_chars=max_excerpt_chars)
    return generator.generate_all_rationales(claims, claim_evaluations)


def format_rationales_report(
    rationales: Dict[str, EvidenceRationale],
    include_scores: bool = True
) -> str:
    """
    Format rationales as readable report.
    
    Args:
        rationales: Dictionary of rationales
        include_scores: Whether to include scores
        
    Returns:
        Formatted report string
    """
    lines = ["EVIDENCE RATIONALES", "=" * 60, ""]
    
    # Group by type
    supporting = {k: v for k, v in rationales.items() if v.rationale_type == 'support'}
    contradicting = {k: v for k, v in rationales.items() if v.rationale_type == 'contradict'}
    
    if supporting:
        lines.append(f"SUPPORTING EVIDENCE ({len(supporting)}):")
        lines.append("-" * 60)
        for i, (claim_id, rationale) in enumerate(supporting.items(), 1):
            lines.append(f"\n{i}. Claim: {rationale.claim_text}")
            if include_scores:
                lines.append(f"   Score: {rationale.consistency_score:.2f} (relevance: {rationale.relevance_score:.2f})")
            lines.append(f'   Evidence: "{rationale.excerpt}"')
        lines.append("")
    
    if contradicting:
        lines.append(f"CONTRADICTING EVIDENCE ({len(contradicting)}):")
        lines.append("-" * 60)
        for i, (claim_id, rationale) in enumerate(contradicting.items(), 1):
            lines.append(f"\n{i}. Claim: {rationale.claim_text}")
            if include_scores:
                lines.append(f"   Score: {rationale.consistency_score:.2f} (relevance: {rationale.relevance_score:.2f})")
            lines.append(f'   Evidence: "{rationale.excerpt}"')
        lines.append("")
    
    lines.append("=" * 60)
    
    return "\n".join(lines)


def export_rationales_to_json(
    rationales: Dict[str, EvidenceRationale]
) -> List[Dict]:
    """
    Export rationales to JSON-serializable format.
    
    Args:
        rationales: Dictionary of rationales
        
    Returns:
        List of rationale dictionaries
    """
    return [r.to_dict() for r in rationales.values()]
