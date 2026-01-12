"""
Comprehensive validation test script.
Tests all pipeline components, validation checks, and output formats.
"""

import sys
import logging
from pathlib import Path
from typing import Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_imports() -> bool:
    """Test all module imports."""
    logger.info("Testing imports...")
    
    try:
        # Core modules
        from ingestion import load_narrative, chunk_narrative
        from models import EmbeddingService
        from reasoning import (
            decompose_backstory,
            map_claims_to_evidence,
            evaluate_all_claims,
            classify_global_consistency,
            generate_evidence_rationales
        )
        from evaluation import (
            generate_results_csv,
            validate_csv_format,
            PipelineValidator,
            validate_output_files
        )
        
        logger.info("✓ All imports successful")
        return True
        
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_example_data_creation() -> bool:
    """Test creation of example data."""
    logger.info("Testing example data creation...")
    
    try:
        from quick_start import create_example_data
        
        narrative_path, backstory_consistent, backstory_inconsistent = create_example_data()
        
        if not Path(narrative_path).exists():
            logger.error(f"✗ Narrative not created: {narrative_path}")
            return False
        
        if not Path(backstory_consistent).exists():
            logger.error(f"✗ Consistent backstory not created: {backstory_consistent}")
            return False
            
        if not Path(backstory_inconsistent).exists():
            logger.error(f"✗ Inconsistent backstory not created: {backstory_inconsistent}")
            return False
        
        logger.info("✓ Example data created successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Example data creation failed: {e}")
        return False


def test_pipeline_execution() -> bool:
    """Test full pipeline execution."""
    logger.info("Testing pipeline execution...")
    
    try:
        from run_pipeline import PipelineRunner
        from quick_start import create_example_data
        
        # Create test data
        narrative_path, backstory_consistent, _ = create_example_data()
        
        # Run pipeline
        runner = PipelineRunner()
        result = runner.run(
            narrative_path=narrative_path,
            backstory_path=backstory_consistent,
            story_id='test_001',
            output_path='output/test_validation.txt',
            csv_output='output/test_validation.csv',
            detailed_output='output/test_validation.json'
        )
        
        # Check result
        if result['prediction'] not in [0, 1]:
            logger.error(f"✗ Invalid prediction: {result['prediction']}")
            return False
        
        if 'validation' not in result:
            logger.error("✗ No validation report in result")
            return False
        
        if 'output_validation' not in result:
            logger.error("✗ No output validation in result")
            return False
        
        logger.info(f"✓ Pipeline executed successfully (prediction: {result['prediction']})")
        return True
        
    except Exception as e:
        logger.error(f"✗ Pipeline execution failed: {e}", exc_info=True)
        return False


def test_validation_checks() -> bool:
    """Test validation module."""
    logger.info("Testing validation checks...")
    
    try:
        from evaluation.validation import PipelineValidator
        
        validator = PipelineValidator()
        
        # Test narrative length validation
        chunks = [
            {'content': 'a' * 500, 'chunk_id': 1},
            {'content': 'b' * 500, 'chunk_id': 2}
        ]
        is_valid, msg = validator.validate_narrative_length('a' * 1000, chunks)
        
        if not is_valid:
            logger.error(f"✗ Narrative length validation failed: {msg}")
            return False
        
        # Test chunk quality validation
        is_valid, msg = validator.validate_chunk_quality(chunks)
        
        if not is_valid:
            logger.error(f"✗ Chunk quality validation failed: {msg}")
            return False
        
        logger.info("✓ Validation checks passed")
        return True
        
    except Exception as e:
        logger.error(f"✗ Validation checks failed: {e}")
        return False


def test_output_formats() -> bool:
    """Test all output formats."""
    logger.info("Testing output formats...")
    
    try:
        from evaluation.validation import validate_output_files
        from run_pipeline import PipelineRunner
        from quick_start import create_example_data
        
        # Create test data
        narrative_path, backstory_consistent, _ = create_example_data()
        
        # Run with all output formats
        runner = PipelineRunner()
        runner.run(
            narrative_path=narrative_path,
            backstory_path=backstory_consistent,
            story_id='test_002',
            output_path='output/test_binary.txt',
            csv_output='output/test_csv.csv',
            detailed_output='output/test_detailed.json'
        )
        
        # Validate outputs
        validation = validate_output_files(
            'output/test_binary.txt',
            'output/test_csv.csv',
            'output/test_detailed.json'
        )
        
        if not all(validation.values()):
            logger.error(f"✗ Output validation failed: {validation}")
            return False
        
        logger.info("✓ All output formats validated")
        return True
        
    except Exception as e:
        logger.error(f"✗ Output format test failed: {e}")
        return False


def test_submission_preparation() -> bool:
    """Test submission preparation."""
    logger.info("Testing submission preparation...")
    
    try:
        from prepare_submission import SubmissionPreparer
        
        preparer = SubmissionPreparer()
        
        # Clean
        preparer.clean_pycache()
        preparer.clean_pyc_files()
        
        # Verify required files
        missing = preparer.verify_required_files()
        
        if missing:
            logger.error(f"✗ Missing required files: {missing}")
            return False
        
        logger.info("✓ Submission preparation successful")
        return True
        
    except Exception as e:
        logger.error(f"✗ Submission preparation failed: {e}")
        return False


def test_consistency_scenarios() -> bool:
    """Test both consistent and inconsistent scenarios."""
    logger.info("Testing consistency scenarios...")
    
    try:
        from run_pipeline import PipelineRunner
        from quick_start import create_example_data
        
        # Create test data
        narrative_path, backstory_consistent, backstory_inconsistent = create_example_data()
        
        runner = PipelineRunner()
        
        # Test consistent scenario
        result_consistent = runner.run(
            narrative_path=narrative_path,
            backstory_path=backstory_consistent,
            story_id='test_consistent'
        )
        
        if result_consistent['prediction'] != 1:
            logger.error(f"✗ Consistent scenario failed: expected 1, got {result_consistent['prediction']}")
            return False
        
        # Test inconsistent scenario
        result_inconsistent = runner.run(
            narrative_path=narrative_path,
            backstory_path=backstory_inconsistent,
            story_id='test_inconsistent'
        )
        
        if result_inconsistent['prediction'] != 0:
            logger.error(f"✗ Inconsistent scenario failed: expected 0, got {result_inconsistent['prediction']}")
            return False
        
        logger.info("✓ Both consistency scenarios passed")
        return True
        
    except Exception as e:
        logger.error(f"✗ Consistency scenario test failed: {e}", exc_info=True)
        return False


def run_all_tests() -> Dict[str, bool]:
    """Run all validation tests."""
    logger.info("\n" + "="*60)
    logger.info("RUNNING COMPREHENSIVE VALIDATION TESTS")
    logger.info("="*60 + "\n")
    
    tests = {
        'imports': test_imports,
        'example_data': test_example_data_creation,
        'validation_checks': test_validation_checks,
        'pipeline_execution': test_pipeline_execution,
        'output_formats': test_output_formats,
        'consistency_scenarios': test_consistency_scenarios,
        'submission_prep': test_submission_preparation,
    }
    
    results = {}
    
    for name, test_func in tests.items():
        try:
            results[name] = test_func()
        except Exception as e:
            logger.error(f"Test '{name}' crashed: {e}", exc_info=True)
            results[name] = False
        
        print()  # Blank line between tests
    
    return results


def main():
    """Main entry point."""
    results = run_all_tests()
    
    # Summary
    logger.info("="*60)
    logger.info("TEST SUMMARY")
    logger.info("="*60)
    
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    
    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info("="*60)
    logger.info(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    logger.info("="*60)
    
    if failed > 0:
        logger.error("\n❌ Some tests failed. Please review errors above.")
        return 1
    else:
        logger.info("\n✅ All tests passed! System ready for submission.")
        return 0


if __name__ == '__main__':
    sys.exit(main())
