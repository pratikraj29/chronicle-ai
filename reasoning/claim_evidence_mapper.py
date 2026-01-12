"""
Claim-evidence mapping module.
Maps backstory claims to narrative chunks with relevance scores.
"""

import logging
from typing import List, Dict, Optional, Literal
from dataclasses import dataclass, asdict
from collections import defaultdict

import numpy as np

from reasoning.claim_decomposer import AtomicClaim
from retrieval import VectorStoreRetriever
from models.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


# Evidence type
EvidenceType = Literal["support", "contradict", "neutral", "unknown"]


@dataclass
class ClaimEvidence:
    """
    Represents a claim-evidence pair with relevance scoring.
    """
    claim_id: str
    claim_text: str
    claim_type: str
    chunk_id: str
    chunk_content: str
    chunk_index: int
    story_id: str
    relevance_score: float  # 0-1, how relevant the chunk is to the claim
    evidence_type: EvidenceType = "unknown"  # support, contradict, neutral
    confidence: float = 0.0  # 0-1, confidence in evidence_type classification
    metadata: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)
    
    def __repr__(self) -> str:
        return (f"ClaimEvidence(claim_id={self.claim_id}, chunk_id={self.chunk_id}, "
                f"relevance={self.relevance_score:.3f}, type={self.evidence_type})")


class ClaimEvidenceMapper:
    """
    Maps backstory claims to narrative chunks as potential evidence.
    Handles one-to-many and many-to-many relationships.
    """
    
    def __init__(
        self,
        vector_store: VectorStoreRetriever,
        embedding_service: Optional[EmbeddingService] = None,
        top_k: int = 5,
        relevance_threshold: float = 0.3
    ):
        """
        Initialize claim-evidence mapper.
        
        Args:
            vector_store: Vector store for retrieving chunks
            embedding_service: Optional embedding service for similarity
            top_k: Number of chunks to retrieve per claim
            relevance_threshold: Minimum relevance score
        """
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.top_k = top_k
        self.relevance_threshold = relevance_threshold
        
        # Storage for claim-evidence pairs
        self.evidence_pairs: List[ClaimEvidence] = []
        
        # Indexes for efficient lookup
        self._claim_to_evidence: Dict[str, List[ClaimEvidence]] = defaultdict(list)
        self._chunk_to_evidence: Dict[str, List[ClaimEvidence]] = defaultdict(list)
        
        logger.info(f"ClaimEvidenceMapper initialized (top_k={top_k}, threshold={relevance_threshold})")
    
    def map_claims_to_evidence(
        self,
        claims: List[AtomicClaim],
        compute_evidence_type: bool = False
    ) -> List[ClaimEvidence]:
        """
        Map all claims to their potential evidence chunks.
        
        Args:
            claims: List of atomic claims to map
            compute_evidence_type: Whether to classify as support/contradict
            
        Returns:
            List of claim-evidence pairs
        """
        logger.info(f"Mapping {len(claims)} claims to evidence chunks")
        
        all_evidence_pairs = []
        
        for claim in claims:
            # Retrieve relevant chunks for this claim
            evidence_pairs = self._map_single_claim(claim, compute_evidence_type)
            all_evidence_pairs.extend(evidence_pairs)
            
            # Update indexes
            for evidence in evidence_pairs:
                self._claim_to_evidence[claim.claim_id].append(evidence)
                self._chunk_to_evidence[evidence.chunk_id].append(evidence)
        
        self.evidence_pairs.extend(all_evidence_pairs)
        
        logger.info(f"Created {len(all_evidence_pairs)} claim-evidence pairs")
        logger.info(f"Average evidence per claim: {len(all_evidence_pairs) / len(claims):.1f}")
        
        return all_evidence_pairs
    
    def _map_single_claim(
        self,
        claim: AtomicClaim,
        compute_evidence_type: bool
    ) -> List[ClaimEvidence]:
        """
        Map a single claim to evidence chunks.
        
        Args:
            claim: Atomic claim
            compute_evidence_type: Whether to classify evidence type
            
        Returns:
            List of evidence pairs for this claim
        """
        # Retrieve relevant chunks
        retrieved_chunks = self.vector_store.retrieve(
            query=claim.text,
            top_k=self.top_k,
            similarity_threshold=self.relevance_threshold
        )
        
        evidence_pairs = []
        
        for chunk in retrieved_chunks:
            # Create evidence pair
            evidence = ClaimEvidence(
                claim_id=claim.claim_id,
                claim_text=claim.text,
                claim_type=claim.claim_type,
                chunk_id=chunk.get('chunk_id', f"chunk_{chunk.get('chunk_index', 0)}"),
                chunk_content=chunk['content'],
                chunk_index=chunk.get('chunk_index', 0),
                story_id=chunk.get('story_id', 'unknown'),
                relevance_score=chunk.get('similarity_score', 0.0),
                metadata={
                    'claim_temporal_marker': claim.temporal_marker,
                    'chunk_word_count': chunk.get('word_count', 0)
                }
            )
            
            # Optionally compute evidence type
            if compute_evidence_type and self.embedding_service:
                evidence_type, confidence = self._classify_evidence_type(claim, chunk)
                evidence.evidence_type = evidence_type
                evidence.confidence = confidence
            
            evidence_pairs.append(evidence)
        
        return evidence_pairs
    
    def _classify_evidence_type(
        self,
        claim: AtomicClaim,
        chunk: Dict
    ) -> tuple[EvidenceType, float]:
        """
        Classify whether chunk supports or contradicts claim.
        
        Args:
            claim: Atomic claim
            chunk: Chunk dictionary
            
        Returns:
            Tuple of (evidence_type, confidence)
        """
        # Simple heuristic-based classification
        # In production, use a fine-tuned NLI model
        
        relevance_score = chunk.get('similarity_score', 0.0)
        
        # High similarity suggests support
        if relevance_score >= 0.7:
            return "support", relevance_score
        elif relevance_score >= 0.5:
            return "neutral", relevance_score * 0.7
        elif relevance_score >= self.relevance_threshold:
            return "unknown", relevance_score * 0.5
        else:
            return "neutral", 0.3
    
    def get_evidence_for_claim(self, claim_id: str) -> List[ClaimEvidence]:
        """
        Get all evidence chunks for a specific claim.
        
        Args:
            claim_id: Claim identifier
            
        Returns:
            List of evidence pairs
        """
        return self._claim_to_evidence.get(claim_id, [])
    
    def get_claims_for_chunk(self, chunk_id: str) -> List[ClaimEvidence]:
        """
        Get all claims that use a specific chunk as evidence.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            List of evidence pairs
        """
        return self._chunk_to_evidence.get(chunk_id, [])
    
    def get_shared_evidence_chunks(self) -> Dict[str, List[str]]:
        """
        Find chunks that serve as evidence for multiple claims.
        
        Returns:
            Dictionary mapping chunk_id to list of claim_ids
        """
        shared_chunks = {}
        
        for chunk_id, evidence_list in self._chunk_to_evidence.items():
            if len(evidence_list) > 1:
                claim_ids = [e.claim_id for e in evidence_list]
                shared_chunks[chunk_id] = claim_ids
        
        return shared_chunks
    
    def get_supporting_evidence(self, claim_id: str) -> List[ClaimEvidence]:
        """Get evidence that supports a claim."""
        all_evidence = self.get_evidence_for_claim(claim_id)
        return [e for e in all_evidence if e.evidence_type == "support"]
    
    def get_contradicting_evidence(self, claim_id: str) -> List[ClaimEvidence]:
        """Get evidence that contradicts a claim."""
        all_evidence = self.get_evidence_for_claim(claim_id)
        return [e for e in all_evidence if e.evidence_type == "contradict"]
    
    def compute_claim_support_score(self, claim_id: str) -> float:
        """
        Compute overall support score for a claim.
        
        Args:
            claim_id: Claim identifier
            
        Returns:
            Support score (0-1)
        """
        evidence_list = self.get_evidence_for_claim(claim_id)
        
        if not evidence_list:
            return 0.0
        
        # Weighted average of relevance scores
        support_scores = [e.relevance_score for e in evidence_list 
                         if e.evidence_type in ["support", "neutral", "unknown"]]
        contradict_scores = [e.relevance_score for e in evidence_list 
                            if e.evidence_type == "contradict"]
        
        if not support_scores and not contradict_scores:
            return 0.0
        
        avg_support = np.mean(support_scores) if support_scores else 0.0
        avg_contradict = np.mean(contradict_scores) if contradict_scores else 0.0
        
        # Support score is positive evidence minus negative evidence
        support_score = max(0.0, avg_support - avg_contradict)
        
        return float(support_score)
    
    def filter_by_relevance(
        self,
        min_relevance: float
    ) -> List[ClaimEvidence]:
        """
        Filter evidence pairs by minimum relevance score.
        
        Args:
            min_relevance: Minimum relevance threshold
            
        Returns:
            Filtered evidence pairs
        """
        return [e for e in self.evidence_pairs if e.relevance_score >= min_relevance]
    
    def get_evidence_summary(self) -> Dict:
        """
        Get summary statistics about evidence mappings.
        
        Returns:
            Summary dictionary
        """
        if not self.evidence_pairs:
            return {}
        
        relevance_scores = [e.relevance_score for e in self.evidence_pairs]
        
        # Count evidence types
        type_counts = defaultdict(int)
        for e in self.evidence_pairs:
            type_counts[e.evidence_type] += 1
        
        # Find shared chunks
        shared_chunks = self.get_shared_evidence_chunks()
        
        summary = {
            'total_evidence_pairs': len(self.evidence_pairs),
            'unique_claims': len(self._claim_to_evidence),
            'unique_chunks': len(self._chunk_to_evidence),
            'avg_evidence_per_claim': len(self.evidence_pairs) / len(self._claim_to_evidence) if self._claim_to_evidence else 0,
            'avg_relevance_score': np.mean(relevance_scores),
            'min_relevance_score': np.min(relevance_scores),
            'max_relevance_score': np.max(relevance_scores),
            'evidence_type_distribution': dict(type_counts),
            'shared_chunks_count': len(shared_chunks),
            'max_claims_per_chunk': max([len(claims) for claims in shared_chunks.values()]) if shared_chunks else 0
        }
        
        return summary
    
    def export_evidence_pairs(self) -> List[Dict]:
        """
        Export all evidence pairs as dictionaries.
        
        Returns:
            List of evidence pair dictionaries
        """
        return [e.to_dict() for e in self.evidence_pairs]


def create_claim_evidence_mapping(
    claims: List[AtomicClaim],
    chunks: List[Dict],
    embedding_service: Optional[EmbeddingService] = None,
    top_k: int = 5,
    relevance_threshold: float = 0.3,
    compute_evidence_type: bool = False
) -> ClaimEvidenceMapper:
    """
    Convenience function to create claim-evidence mapping.
    
    Args:
        claims: List of atomic claims
        chunks: List of chunk dictionaries
        embedding_service: Optional embedding service for similarity computation
        top_k: Evidence chunks per claim
        relevance_threshold: Minimum relevance score
        compute_evidence_type: Whether to classify evidence type
        
    Returns:
        Initialized and populated ClaimEvidenceMapper
    """
    from retrieval.vector_store import create_vector_store
    
    # Create vector store (reuse embedding service!)
    vector_store = create_vector_store(chunks, embedding_service=embedding_service)
    
    # Create mapper
    mapper = ClaimEvidenceMapper(
        vector_store=vector_store,
        embedding_service=embedding_service,
        top_k=top_k,
        relevance_threshold=relevance_threshold
    )
    
    # Map claims to evidence
    mapper.map_claims_to_evidence(claims, compute_evidence_type=compute_evidence_type)
    
    return mapper


def analyze_claim_support(
    mapper: ClaimEvidenceMapper,
    claims: List[AtomicClaim]
) -> Dict[str, Dict]:
    """
    Analyze support for each claim.
    
    Args:
        mapper: ClaimEvidenceMapper with mappings
        claims: List of claims
        
    Returns:
        Dictionary mapping claim_id to support analysis
    """
    analysis = {}
    
    for claim in claims:
        evidence_list = mapper.get_evidence_for_claim(claim.claim_id)
        support_score = mapper.compute_claim_support_score(claim.claim_id)
        
        analysis[claim.claim_id] = {
            'claim_text': claim.text,
            'claim_type': claim.claim_type,
            'evidence_count': len(evidence_list),
            'support_score': support_score,
            'supporting_chunks': len(mapper.get_supporting_evidence(claim.claim_id)),
            'contradicting_chunks': len(mapper.get_contradicting_evidence(claim.claim_id)),
            'avg_relevance': np.mean([e.relevance_score for e in evidence_list]) if evidence_list else 0.0
        }
    
    return analysis
