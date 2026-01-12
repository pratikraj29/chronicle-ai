"""
Character backstory claim decomposition module.
Decomposes hypothetical character backstories into atomic claims about early life,
beliefs, fears, motivations, and assumptions that can be causally validated against
observed events in the novel.
"""

import logging
from typing import List, Dict, Optional, Literal
from dataclasses import dataclass, asdict
from datetime import datetime
import re

logger = logging.getLogger(__name__)


# Claim type definitions for character backstory validation
# Types map to different aspects of character past that could causally influence story events
ClaimType = Literal["event", "belief", "motivation", "assumption", "fear", "relationship", "ability"]


@dataclass
class AtomicClaim:
    """
    Structured representation of an atomic backstory claim.
    Each claim represents a discrete aspect of the character's past that could
    causally influence their later behaviors, decisions, or story outcomes.
    
    Claim types:
    - event: Early life events (childhood experiences, formative moments)
    - belief: Core beliefs and worldviews held by the character
    - fear: Fears, anxieties, or traumas from the past
    - motivation: Driving motivations, goals, or desires
    - assumption: Implicit assumptions about the world
    - relationship: Key relationships that shaped the character
    - ability: Skills, training, or capabilities acquired
    """
    claim_id: str
    claim_type: ClaimType
    text: str
    subject: Optional[str] = None
    predicate: Optional[str] = None
    object: Optional[str] = None
    temporal_marker: Optional[str] = None  # e.g., "childhood", "age 12", "before training"
    confidence: float = 1.0  # 0-1, how confident we are in extracting this claim
    source_sentence: Optional[str] = None
    metadata: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert claim to dictionary."""
        return asdict(self)
    
    def __repr__(self) -> str:
        return f"AtomicClaim(type={self.claim_type}, text='{self.text[:50]}...')"


class ClaimDecomposer:
    """
    Breaks hypothetical backstory into structured claims about the character's
    early life, beliefs, fears, motivations, and assumptions about the world.
    Each claim will be tested against evidence from across the entire novel to
    determine if the character's later actions, decisions, and outcomes can
    logically arise from that proposed past.
    """
    
    def __init__(self, extract_relationships: bool = True):
        """
        Initialize the claim decomposer.
        
        Args:
            extract_relationships: Whether to extract relationship claims
        """
        self.extract_relationships = extract_relationships
        
        # Patterns for claim extraction
        self._event_patterns = [
            r'(was|were|had|became|went|arrived|discovered|found|met|trained|studied|learned)',
            r'(born|raised|grew up|lived|moved|traveled)',
            r'(fought|defeated|won|lost|escaped|survived)'
        ]
        
        self._belief_patterns = [
            r'believed that',
            r'thought that',
            r'knew that',
            r'understood that',
            r'felt that',
            r'considered'
        ]
        
        self._motivation_patterns = [
            r'wanted to',
            r'sought to',
            r'hoped to',
            r'intended to',
            r'wished to',
            r'aimed to',
            r'desired'
        ]
        
        self._fear_patterns = [
            r'feared',
            r'was afraid',
            r'dreaded',
            r'worried',
            r'anxious about',
            r'terrified',
            r'traumatized by'
        ]
        
        self._assumption_patterns = [
            r'assumed',
            r'supposed',
            r'expected',
            r'anticipated',
            r'presumed'
        ]
        
        logger.info("ClaimDecomposer initialized")
    
    def decompose(self, backstory: str, story_id: str = "backstory") -> List[AtomicClaim]:
        """
        Decompose backstory into atomic claims.
        
        Args:
            backstory: Full backstory text
            story_id: Identifier for this backstory
            
        Returns:
            List of atomic claims
        """
        logger.info(f"Decomposing backstory '{story_id}' into atomic claims")
        
        # Split into sentences
        sentences = self._split_sentences(backstory)
        logger.debug(f"Split into {len(sentences)} sentences")
        
        claims = []
        claim_counter = 0
        
        # Process each sentence
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Extract different types of claims
            sentence_claims = []
            
            # Extract events
            event_claims = self._extract_events(sentence, story_id, claim_counter)
            sentence_claims.extend(event_claims)
            claim_counter += len(event_claims)
            
            # Extract beliefs
            belief_claims = self._extract_beliefs(sentence, story_id, claim_counter)
            sentence_claims.extend(belief_claims)
            claim_counter += len(belief_claims)
            
            # Extract motivations
            motivation_claims = self._extract_motivations(sentence, story_id, claim_counter)
            sentence_claims.extend(motivation_claims)
            claim_counter += len(motivation_claims)
            
            # Extract fears
            fear_claims = self._extract_fears(sentence, story_id, claim_counter)
            sentence_claims.extend(fear_claims)
            claim_counter += len(fear_claims)
            
            # Extract assumptions
            assumption_claims = self._extract_assumptions(sentence, story_id, claim_counter)
            sentence_claims.extend(assumption_claims)
            claim_counter += len(assumption_claims)
            
            # If no specific patterns matched, treat as general fact
            if not sentence_claims:
                fact_claim = self._create_fact_claim(sentence, story_id, claim_counter)
                sentence_claims.append(fact_claim)
                claim_counter += 1
            
            claims.extend(sentence_claims)
        
        logger.info(f"Extracted {len(claims)} atomic claims from backstory")
        return claims
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting (can be enhanced with spaCy/NLTK)
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _extract_events(
        self,
        sentence: str,
        story_id: str,
        claim_id_start: int
    ) -> List[AtomicClaim]:
        """Extract event claims from sentence."""
        claims = []
        
        # Check for event patterns
        for pattern in self._event_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                # Extract temporal markers
                temporal = self._extract_temporal_marker(sentence)
                
                # Create claim
                claim = AtomicClaim(
                    claim_id=f"{story_id}_claim_{claim_id_start + len(claims)}",
                    claim_type="event",
                    text=sentence,
                    temporal_marker=temporal,
                    source_sentence=sentence,
                    metadata={"pattern": pattern}
                )
                
                # Try to extract subject-predicate-object
                spo = self._extract_spo(sentence)
                if spo:
                    claim.subject = spo.get('subject')
                    claim.predicate = spo.get('predicate')
                    claim.object = spo.get('object')
                
                claims.append(claim)
                break  # Only one event per sentence for now
        
        return claims
    
    def _extract_beliefs(
        self,
        sentence: str,
        story_id: str,
        claim_id_start: int
    ) -> List[AtomicClaim]:
        """Extract belief claims from sentence."""
        claims = []
        
        for pattern in self._belief_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                claim = AtomicClaim(
                    claim_id=f"{story_id}_claim_{claim_id_start + len(claims)}",
                    claim_type="belief",
                    text=sentence,
                    source_sentence=sentence,
                    metadata={"pattern": pattern}
                )
                
                # Extract the belief content (what comes after "believed that", etc.)
                belief_content = self._extract_after_pattern(sentence, pattern)
                if belief_content:
                    claim.object = belief_content
                
                claims.append(claim)
                break
        
        return claims
    
    def _extract_motivations(
        self,
        sentence: str,
        story_id: str,
        claim_id_start: int
    ) -> List[AtomicClaim]:
        """Extract motivation claims from sentence."""
        claims = []
        
        for pattern in self._motivation_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                claim = AtomicClaim(
                    claim_id=f"{story_id}_claim_{claim_id_start + len(claims)}",
                    claim_type="motivation",
                    text=sentence,
                    source_sentence=sentence,
                    metadata={"pattern": pattern}
                )
                
                # Extract the goal/desire
                goal = self._extract_after_pattern(sentence, pattern)
                if goal:
                    claim.object = goal
                
                claims.append(claim)
                break
        
        return claims
    
    def _extract_fears(
        self,
        sentence: str,
        story_id: str,
        claim_id_start: int
    ) -> List[AtomicClaim]:
        """Extract fear/anxiety claims from sentence."""
        claims = []
        
        for pattern in self._fear_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                claim = AtomicClaim(
                    claim_id=f"{story_id}_claim_{claim_id_start + len(claims)}",
                    claim_type="fear",
                    text=sentence,
                    source_sentence=sentence,
                    metadata={"pattern": pattern}
                )
                
                # Extract what is feared
                fear_content = self._extract_after_pattern(sentence, pattern)
                if fear_content:
                    claim.object = fear_content
                
                claims.append(claim)
                break
        
        return claims
    
    def _extract_assumptions(
        self,
        sentence: str,
        story_id: str,
        claim_id_start: int
    ) -> List[AtomicClaim]:
        """Extract assumption claims from sentence."""
        claims = []
        
        for pattern in self._assumption_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                claim = AtomicClaim(
                    claim_id=f"{story_id}_claim_{claim_id_start + len(claims)}",
                    claim_type="assumption",
                    text=sentence,
                    source_sentence=sentence,
                    metadata={"pattern": pattern}
                )
                
                # Extract the assumed content
                assumption_content = self._extract_after_pattern(sentence, pattern)
                if assumption_content:
                    claim.object = assumption_content
                
                claims.append(claim)
                break
        
        return claims
    
    def _create_fact_claim(
        self,
        sentence: str,
        story_id: str,
        claim_id: int
    ) -> AtomicClaim:
        """Create a general fact claim from sentence."""
        return AtomicClaim(
            claim_id=f"{story_id}_claim_{claim_id}",
            claim_type="fact",
            text=sentence,
            source_sentence=sentence,
            confidence=0.8  # Lower confidence for general facts
        )
    
    def _extract_temporal_marker(self, sentence: str) -> Optional[str]:
        """Extract temporal information from sentence."""
        temporal_patterns = [
            r'at age (\d+)',
            r'when (?:he|she|they) (?:was|were) (\d+)',
            r'in (?:his|her|their) (childhood|youth|early years)',
            r'(before|after|during) (.+)',
            r'(\d+) years? (?:ago|earlier|later)',
            r'in the (past|present|future)'
        ]
        
        for pattern in temporal_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_spo(self, sentence: str) -> Optional[Dict[str, str]]:
        """
        Extract subject-predicate-object triple (simplified).
        In production, use spaCy or similar for proper dependency parsing.
        """
        # Simplified extraction - just identify common subjects
        subjects = ['he', 'she', 'they', 'the hero', 'aria', 'the character']
        
        sentence_lower = sentence.lower()
        for subject in subjects:
            if subject in sentence_lower:
                # Very basic extraction
                return {
                    'subject': subject,
                    'predicate': 'has_property',
                    'object': sentence
                }
        
        return None
    
    def _extract_after_pattern(self, sentence: str, pattern: str) -> Optional[str]:
        """Extract text that comes after a pattern."""
        match = re.search(pattern, sentence, re.IGNORECASE)
        if match:
            after_text = sentence[match.end():].strip()
            # Clean up
            after_text = re.sub(r'^\s*that\s+', '', after_text, flags=re.IGNORECASE)
            return after_text
        return None
    
    def categorize_claims_by_type(self, claims: List[AtomicClaim]) -> Dict[str, List[AtomicClaim]]:
        """
        Categorize claims by type.
        
        Args:
            claims: List of atomic claims
            
        Returns:
            Dictionary mapping claim types to lists of claims
        """
        categorized = {
            'event': [],
            'belief': [],
            'motivation': [],
            'assumption': [],
            'relationship': [],
            'ability': [],
            'fact': []
        }
        
        for claim in claims:
            categorized[claim.claim_type].append(claim)
        
        return categorized
    
    def filter_by_temporal(
        self,
        claims: List[AtomicClaim],
        temporal_keywords: List[str]
    ) -> List[AtomicClaim]:
        """
        Filter claims by temporal markers.
        
        Args:
            claims: List of claims
            temporal_keywords: Keywords to filter by (e.g., ['childhood', 'early'])
            
        Returns:
            Filtered claims
        """
        filtered = []
        for claim in claims:
            if claim.temporal_marker:
                for keyword in temporal_keywords:
                    if keyword.lower() in claim.temporal_marker.lower():
                        filtered.append(claim)
                        break
        
        return filtered
    
    def get_early_life_claims(self, claims: List[AtomicClaim]) -> List[AtomicClaim]:
        """Extract claims specifically about early life."""
        early_keywords = ['childhood', 'young', 'early', 'birth', 'born', 'raised', 'age']
        return self.filter_by_temporal(claims, early_keywords)


def decompose_backstory(
    backstory: str,
    story_id: str = "backstory"
) -> List[AtomicClaim]:
    """
    Convenience function to decompose a backstory into claims.
    
    Args:
        backstory: Backstory text
        story_id: Story identifier
        
    Returns:
        List of atomic claims
    """
    decomposer = ClaimDecomposer()
    return decomposer.decompose(backstory, story_id)


def claims_to_text_list(claims: List[AtomicClaim]) -> List[str]:
    """
    Convert claims to simple text list.
    
    Args:
        claims: List of atomic claims
        
    Returns:
        List of claim text strings
    """
    return [claim.text for claim in claims]


def claims_to_dict_list(claims: List[AtomicClaim]) -> List[Dict]:
    """
    Convert claims to list of dictionaries.
    
    Args:
        claims: List of atomic claims
        
    Returns:
        List of claim dictionaries
    """
    return [claim.to_dict() for claim in claims]


def get_claim_summary(claims: List[AtomicClaim]) -> Dict[str, any]:
    """
    Get summary statistics about claims.
    
    Args:
        claims: List of claims
        
    Returns:
        Summary dictionary
    """
    decomposer = ClaimDecomposer()
    categorized = decomposer.categorize_claims_by_type(claims)
    
    summary = {
        'total_claims': len(claims),
        'by_type': {
            claim_type: len(claim_list)
            for claim_type, claim_list in categorized.items()
            if claim_list
        },
        'with_temporal_markers': sum(1 for c in claims if c.temporal_marker),
        'average_confidence': sum(c.confidence for c in claims) / len(claims) if claims else 0
    }
    
    return summary
