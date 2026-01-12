"""
Reasoning module for narrative consistency classification.

Includes claim decomposition, consistency checking, and classification logic.
Supports claim-evidence mapping with relevance scoring.
Provides consistency evaluation with rule-based and optional LLM scoring.
Aggregates claim scores into global binary decision.
"""

from .claim_decomposer import (
    AtomicClaim,
    ClaimDecomposer,
    decompose_backstory,
    claims_to_text_list,
    claims_to_dict_list,
    get_claim_summary
)
from .claim_evidence_mapper import (
    ClaimEvidence,
    ClaimEvidenceMapper,
    create_claim_evidence_mapping,
    analyze_claim_support
)
from .consistency_evaluator import (
    ConsistencyScore,
    ConsistencyEvaluator,
    evaluate_all_claims,
    get_consistency_summary
)
from .global_consistency_classifier import (
    GlobalConsistencyResult,
    GlobalConsistencyClassifier,
    classify_global_consistency,
    get_binary_decision,
    explain_decision
)
from .evidence_rationale import (
    EvidenceRationale,
    EvidenceRationaleGenerator,
    generate_evidence_rationales,
    format_rationales_report,
    export_rationales_to_json
)

__all__ = [
    'AtomicClaim',
    'ClaimDecomposer',
    'decompose_backstory',
    'claims_to_text_list',
    'claims_to_dict_list',
    'get_claim_summary',
    'ClaimEvidence',
    'ClaimEvidenceMapper',
    'create_claim_evidence_mapping',
    'analyze_claim_support',
    'ConsistencyScore',
    'ConsistencyEvaluator',
    'evaluate_all_claims',
    'get_consistency_summary',
    'GlobalConsistencyResult',
    'GlobalConsistencyClassifier',
    'classify_global_consistency',
    'get_binary_decision',
    'explain_decision',
    'EvidenceRationale',
    'EvidenceRationaleGenerator',
    'generate_evidence_rationales',
    'format_rationales_report',
    'export_rationales_to_json'
]
