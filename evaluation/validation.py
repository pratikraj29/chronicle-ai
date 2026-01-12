"""
Validation and sanity checks for the pipeline.
Validates long-context handling, retrieval coverage, and prediction stability.
"""

import logging
from typing import List, Dict, Any, Tuple
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)


class PipelineValidator:
    """
    Validates pipeline components and outputs.
    Performs sanity checks on long-context handling, retrieval, and predictions.
    """
    
    def __init__(self):
        self.validation_results = []
        
    def validate_narrative_length(
        self,
        narrative_text: str,
        chunks: List[Dict],
        min_length: int = 1000
    ) -> Tuple[bool, str]:
        """
        Validate that long narratives are properly handled.
        
        Args:
            narrative_text: Original narrative text
            chunks: Chunked narrative
            min_length: Minimum length to consider "long-context"
            
        Returns:
            (is_valid, message) tuple
        """
        narrative_len = len(narrative_text)
        total_chunk_chars = sum(len(chunk['content']) for chunk in chunks)
        
        # Check for truncation
        coverage_ratio = total_chunk_chars / narrative_len if narrative_len > 0 else 0
        
        if coverage_ratio < 0.95:
            msg = (
                f"⚠ WARNING: Potential truncation detected! "
                f"Original: {narrative_len} chars, Chunked: {total_chunk_chars} chars "
                f"({coverage_ratio:.1%} coverage)"
            )
            logger.warning(msg)
            self.validation_results.append({'check': 'narrative_length', 'status': 'warning', 'message': msg})
            return False, msg
        
        if narrative_len >= min_length:
            msg = (
                f"✓ Long-context handling validated: {narrative_len} chars "
                f"chunked into {len(chunks)} chunks ({coverage_ratio:.1%} coverage)"
            )
            logger.info(msg)
            self.validation_results.append({'check': 'narrative_length', 'status': 'pass', 'message': msg})
            return True, msg
        else:
            msg = f"ℹ Short narrative: {narrative_len} chars (< {min_length})"
            logger.info(msg)
            self.validation_results.append({'check': 'narrative_length', 'status': 'info', 'message': msg})
            return True, msg
    
    def validate_chunk_quality(
        self,
        chunks: List[Dict],
        min_chunk_size: int = 50,
        max_chunk_size: int = 2000
    ) -> Tuple[bool, str]:
        """
        Validate chunk sizes and quality.
        
        Args:
            chunks: List of chunks
            min_chunk_size: Minimum acceptable chunk size
            max_chunk_size: Maximum acceptable chunk size
            
        Returns:
            (is_valid, message) tuple
        """
        if not chunks:
            msg = "✗ ERROR: No chunks created!"
            logger.error(msg)
            self.validation_results.append({'check': 'chunk_quality', 'status': 'fail', 'message': msg})
            return False, msg
        
        chunk_sizes = [len(chunk['content']) for chunk in chunks]
        avg_size = sum(chunk_sizes) / len(chunk_sizes)
        min_size = min(chunk_sizes)
        max_size = max(chunk_sizes)
        
        # Check for problematic chunks
        too_small = [s for s in chunk_sizes if s < min_chunk_size]
        too_large = [s for s in chunk_sizes if s > max_chunk_size]
        
        issues = []
        if too_small:
            issues.append(f"{len(too_small)} chunks < {min_chunk_size} chars")
        if too_large:
            issues.append(f"{len(too_large)} chunks > {max_chunk_size} chars")
        
        if issues:
            msg = f"⚠ Chunk quality issues: {', '.join(issues)}"
            logger.warning(msg)
            self.validation_results.append({'check': 'chunk_quality', 'status': 'warning', 'message': msg})
        else:
            msg = f"✓ Chunk quality validated: {len(chunks)} chunks (avg: {avg_size:.0f} chars, range: {min_size}-{max_size})"
            logger.info(msg)
            self.validation_results.append({'check': 'chunk_quality', 'status': 'pass', 'message': msg})
        
        return True, msg
    
    def validate_retrieval_coverage(
        self,
        claims: List,
        evidence_mapper,
        min_coverage: float = 0.8
    ) -> Tuple[bool, str]:
        """
        Validate that most claims have evidence.
        
        Args:
            claims: List of claims
            evidence_mapper: ClaimEvidenceMapper instance
            min_coverage: Minimum fraction of claims with evidence
            
        Returns:
            (is_valid, message) tuple
        """
        if not claims:
            msg = "⚠ No claims to validate"
            logger.warning(msg)
            self.validation_results.append({'check': 'retrieval_coverage', 'status': 'warning', 'message': msg})
            return False, msg
        
        claims_with_evidence = 0
        total_evidence = 0
        
        for claim in claims:
            evidence = evidence_mapper.get_evidence_for_claim(claim.claim_id)
            if evidence:
                claims_with_evidence += 1
                total_evidence += len(evidence)
        
        coverage = claims_with_evidence / len(claims) if claims else 0
        avg_evidence = total_evidence / len(claims) if claims else 0
        
        if coverage < min_coverage:
            msg = (
                f"⚠ Low retrieval coverage: {claims_with_evidence}/{len(claims)} claims "
                f"({coverage:.1%}) have evidence (threshold: {min_coverage:.1%})"
            )
            logger.warning(msg)
            self.validation_results.append({'check': 'retrieval_coverage', 'status': 'warning', 'message': msg})
            return False, msg
        else:
            msg = (
                f"✓ Retrieval coverage validated: {claims_with_evidence}/{len(claims)} claims "
                f"({coverage:.1%}) have evidence (avg: {avg_evidence:.1f} per claim)"
            )
            logger.info(msg)
            self.validation_results.append({'check': 'retrieval_coverage', 'status': 'pass', 'message': msg})
            return True, msg
    
    def validate_claim_decomposition(
        self,
        backstory_text: str,
        claims: List,
        min_claims: int = 1,
        max_claims: int = 50
    ) -> Tuple[bool, str]:
        """
        Validate claim decomposition quality.
        
        Args:
            backstory_text: Original backstory
            claims: Decomposed claims
            min_claims: Minimum expected claims
            max_claims: Maximum expected claims
            
        Returns:
            (is_valid, message) tuple
        """
        num_claims = len(claims)
        
        if num_claims < min_claims:
            msg = f"⚠ Few claims extracted: {num_claims} (expected ≥ {min_claims})"
            logger.warning(msg)
            self.validation_results.append({'check': 'claim_decomposition', 'status': 'warning', 'message': msg})
            return False, msg
        
        if num_claims > max_claims:
            msg = f"⚠ Many claims extracted: {num_claims} (expected ≤ {max_claims})"
            logger.warning(msg)
            self.validation_results.append({'check': 'claim_decomposition', 'status': 'warning', 'message': msg})
        
        # Check claim types diversity
        claim_types = [claim.claim_type for claim in claims]
        unique_types = set(claim_types)
        
        msg = f"✓ Claim decomposition validated: {num_claims} claims across {len(unique_types)} types"
        logger.info(msg)
        self.validation_results.append({'check': 'claim_decomposition', 'status': 'pass', 'message': msg})
        
        return True, msg
    
    def validate_prediction_stability(
        self,
        global_result,
        min_confidence: float = 0.5
    ) -> Tuple[bool, str]:
        """
        Validate prediction confidence and stability.
        
        Args:
            global_result: GlobalConsistencyResult instance
            min_confidence: Minimum acceptable confidence
            
        Returns:
            (is_valid, message) tuple
        """
        confidence = global_result.confidence
        prediction = global_result.is_consistent
        
        if confidence < min_confidence:
            msg = (
                f"⚠ Low prediction confidence: {confidence:.1%} "
                f"(threshold: {min_confidence:.1%}) - prediction may be unstable"
            )
            logger.warning(msg)
            self.validation_results.append({'check': 'prediction_stability', 'status': 'warning', 'message': msg})
            return False, msg
        
        # Check for edge case: score close to threshold
        threshold = 0.3  # Default threshold
        score_distance = abs(global_result.global_score - threshold)
        
        if score_distance < 0.1:
            msg = (
                f"⚠ Prediction near threshold: score={global_result.global_score:.3f}, "
                f"threshold={threshold} (distance={score_distance:.3f})"
            )
            logger.warning(msg)
            self.validation_results.append({'check': 'prediction_stability', 'status': 'warning', 'message': msg})
        
        msg = (
            f"✓ Prediction stable: {prediction} with {confidence:.1%} confidence "
            f"(score: {global_result.global_score:.3f})"
        )
        logger.info(msg)
        self.validation_results.append({'check': 'prediction_stability', 'status': 'pass', 'message': msg})
        
        return True, msg
    
    def validate_consistency_distribution(
        self,
        global_result
    ) -> Tuple[bool, str]:
        """
        Validate distribution of consistency types.
        
        Args:
            global_result: GlobalConsistencyResult instance
            
        Returns:
            (is_valid, message) tuple
        """
        total = global_result.total_claims
        supported = global_result.supported_claims
        contradicted = global_result.contradicted_claims
        neutral = global_result.neutral_claims
        
        if total == 0:
            msg = "⚠ No claims to evaluate"
            logger.warning(msg)
            self.validation_results.append({'check': 'consistency_distribution', 'status': 'warning', 'message': msg})
            return False, msg
        
        # Check for suspicious patterns
        if supported == 0 and contradicted == 0:
            msg = f"⚠ All {total} claims are neutral - may indicate retrieval issues"
            logger.warning(msg)
            self.validation_results.append({'check': 'consistency_distribution', 'status': 'warning', 'message': msg})
            return False, msg
        
        msg = (
            f"✓ Consistency distribution: {supported} supported, {contradicted} contradicted, "
            f"{neutral} neutral, {global_result.constrained_claims} constrained"
        )
        logger.info(msg)
        self.validation_results.append({'check': 'consistency_distribution', 'status': 'pass', 'message': msg})
        
        return True, msg
    
    def run_full_validation(
        self,
        narrative_text: str,
        backstory_text: str,
        chunks: List[Dict],
        claims: List,
        evidence_mapper,
        global_result
    ) -> Dict[str, Any]:
        """
        Run all validation checks.
        
        Args:
            narrative_text: Original narrative
            backstory_text: Original backstory
            chunks: Chunked narrative
            claims: Decomposed claims
            evidence_mapper: ClaimEvidenceMapper
            global_result: GlobalConsistencyResult
            
        Returns:
            Validation report dictionary
        """
        logger.info("\n" + "="*60)
        logger.info("RUNNING VALIDATION CHECKS")
        logger.info("="*60)
        
        self.validation_results = []
        
        # Run all checks
        self.validate_narrative_length(narrative_text, chunks)
        self.validate_chunk_quality(chunks)
        self.validate_claim_decomposition(backstory_text, claims)
        self.validate_retrieval_coverage(claims, evidence_mapper)
        self.validate_prediction_stability(global_result)
        self.validate_consistency_distribution(global_result)
        
        # Summarize
        passed = sum(1 for r in self.validation_results if r['status'] == 'pass')
        warnings = sum(1 for r in self.validation_results if r['status'] == 'warning')
        failed = sum(1 for r in self.validation_results if r['status'] == 'fail')
        
        logger.info("\n" + "="*60)
        logger.info("VALIDATION SUMMARY")
        logger.info("="*60)
        logger.info(f"Passed: {passed}")
        logger.info(f"Warnings: {warnings}")
        logger.info(f"Failed: {failed}")
        logger.info("="*60)
        
        return {
            'passed': passed,
            'warnings': warnings,
            'failed': failed,
            'total': len(self.validation_results),
            'results': self.validation_results
        }


def validate_output_files(
    output_path: str = None,
    csv_path: str = None,
    detailed_path: str = None
) -> Dict[str, bool]:
    """
    Validate that output files were created correctly.
    
    Args:
        output_path: Path to binary output file
        csv_path: Path to CSV output file
        detailed_path: Path to detailed JSON output file
        
    Returns:
        Dictionary of validation results
    """
    results = {}
    
    if output_path:
        output_file = Path(output_path)
        exists = output_file.exists()
        
        if exists:
            content = output_file.read_text().strip()
            valid = content in ['0', '1']
            results['binary_output'] = valid
            
            if valid:
                logger.info(f"✓ Binary output validated: {output_path}")
            else:
                logger.error(f"✗ Binary output invalid: {output_path} (content: '{content}')")
        else:
            results['binary_output'] = False
            logger.error(f"✗ Binary output not found: {output_path}")
    
    if csv_path:
        from evaluation.csv_generator import validate_csv_format
        
        csv_file = Path(csv_path)
        if csv_file.exists():
            valid = validate_csv_format(csv_path)
            results['csv_output'] = valid
            
            if valid:
                logger.info(f"✓ CSV output validated: {csv_path}")
            else:
                logger.error(f"✗ CSV output invalid: {csv_path}")
        else:
            results['csv_output'] = False
            logger.error(f"✗ CSV output not found: {csv_path}")
    
    if detailed_path:
        detailed_file = Path(detailed_path)
        exists = detailed_file.exists()
        results['detailed_output'] = exists
        
        if exists:
            logger.info(f"✓ Detailed output created: {detailed_path}")
        else:
            logger.error(f"✗ Detailed output not found: {detailed_path}")
    
    return results


def compute_file_hash(file_path: str) -> str:
    """
    Compute MD5 hash of a file for integrity checking.
    
    Args:
        file_path: Path to file
        
    Returns:
        MD5 hash string
    """
    md5_hash = hashlib.md5()
    
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    
    return md5_hash.hexdigest()
