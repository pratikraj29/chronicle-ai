"""
Character Backstory Causal Validation Pipeline.
CLI for validating whether a character's hypothetical backstory can logically
produce the behaviors, decisions, and outcomes observed across a full novel.
"""

import argparse
import logging
import sys
from pathlib import Path
import yaml
import json
from typing import Optional

# Import file utilities
from utils.file_utils import read_text_file

# Import pipeline components
from ingestion.chunker import SemanticChunker
from models.embedding_service import EmbeddingService
from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_claims
from reasoning.global_consistency_classifier import classify_global_consistency, explain_decision
from reasoning.evidence_rationale import generate_evidence_rationales
from evaluation.csv_generator import generate_results_csv, validate_csv_format
from evaluation.validation import PipelineValidator, validate_output_files

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PipelineRunner:
    """
    End-to-end pipeline for character backstory causal validation.
    
    Takes a complete novel (ingested without summarization) and hypothetical backstory,
    analyzes whether character's later actions/decisions/outcomes can logically arise
    from proposed past. Uses constraint-based reasoning to detect deep narrative
    incompatibilities. Returns binary decision with verbatim evidence excerpts.
    """
    
    def __init__(self, config_path: str = "configs/config.yaml"):
        """
        Initialize pipeline runner.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.embedding_service = None
        
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file."""
        config_file = Path(config_path)
        
        if not config_file.exists():
            logger.warning(f"Config file not found: {config_path}, using defaults")
            return self._get_default_config()
        
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        logger.info(f"Configuration loaded from {config_path}")
        return config
    
    def _get_default_config(self) -> dict:
        """Get default configuration."""
        return {
            'model': {
                'name': 'sentence-transformers/all-MiniLM-L6-v2',
                'max_length': 512
            },
            'chunking': {
                'chunk_size': 1000,
                'overlap': 200,
                'preserve_paragraphs': True
            },
            'retrieval': {
                'top_k': 5,
                'similarity_threshold': 0.3
            },
            'classification': {
                'contradiction_weight': 3.0,
                'consistency_threshold': 0.3
            }
        }
    
    def _initialize_components(self):
        """Initialize pipeline components."""
        if self.embedding_service is None:
            model_config = self.config.get('model', {})
            self.embedding_service = EmbeddingService(
                model_name=model_config.get('name', 'sentence-transformers/all-MiniLM-L6-v2')
            )
            logger.info("Pipeline components initialized")
    
    def run(
        self,
        narrative_path: str,
        backstory_path: str,
        output_path: Optional[str] = None,
        csv_output: Optional[str] = None,
        detailed_output: Optional[str] = None,
        story_id: Optional[str] = None
    ) -> dict:
        """
        Run the full pipeline end-to-end.
        
        Args:
            narrative_path: Path to narrative text file
            backstory_path: Path to backstory text file
            output_path: Path to output binary prediction
            csv_output: Path to CSV output
            detailed_output: Path to detailed JSON output
            story_id: Story identifier (default: narrative filename)
            
        Returns:
            Dictionary with results
        """
        logger.info("="*60)
        logger.info("NARRATIVE CONSISTENCY CLASSIFICATION PIPELINE")
        logger.info("="*60)
        
        # Validate inputs
        narrative_file = Path(narrative_path)
        backstory_file = Path(backstory_path)
        
        if not narrative_file.exists():
            raise FileNotFoundError(f"Narrative file not found: {narrative_path}")
        if not backstory_file.exists():
            raise FileNotFoundError(f"Backstory file not found: {backstory_path}")
        
        # Load inputs
        logger.info(f"\n[1/7] Loading inputs...")
        narrative_text = read_text_file(str(narrative_file))
        backstory_text = read_text_file(str(backstory_file))
        
        if not story_id:
            story_id = narrative_file.stem
        
        logger.info(f"  Story ID: {story_id}")
        logger.info(f"  Narrative: {len(narrative_text)} characters")
        logger.info(f"  Backstory: {len(backstory_text)} characters")
        
        # Initialize components
        logger.info(f"\n[2/7] Initializing components...")
        self._initialize_components()
        
        chunker_config = self.config.get('chunking', {})
        chunker = SemanticChunker(
            chunk_size=chunker_config.get('chunk_size', 1000),
            overlap=chunker_config.get('overlap', 200),
            preserve_paragraphs=chunker_config.get('preserve_paragraphs', True)
        )
        
        # Chunk narrative
        logger.info(f"\n[3/7] Chunking narrative...")
        chunks = chunker.chunk_narrative(narrative_text, story_id)
        logger.info(f"  Created {len(chunks)} chunks")
        
        # Decompose backstory
        logger.info(f"\n[4/7] Decomposing backstory into claims...")
        claims = decompose_backstory(backstory_text, story_id=f"{story_id}_backstory")
        logger.info(f"  Extracted {len(claims)} atomic claims")
        
        # Map claims to evidence
        logger.info(f"\n[5/7] Mapping claims to evidence chunks...")
        retrieval_config = self.config.get('retrieval', {})
        mapper = create_claim_evidence_mapping(
            claims=claims,
            chunks=chunks,
            embedding_service=self.embedding_service,
            top_k=retrieval_config.get('top_k', 5),
            relevance_threshold=retrieval_config.get('similarity_threshold', 0.3)
        )
        logger.info(f"  Created claim-evidence mappings")
        
        # Evaluate consistency
        logger.info(f"\n[6/7] Evaluating claim-level consistency...")
        claim_evaluations = evaluate_all_claims(claims, mapper, self.embedding_service)
        logger.info(f"  Evaluated {len(claim_evaluations)} claims")
        
        # Aggregate to global decision
        logger.info(f"\n[7/7] Aggregating to global binary decision...")
        classification_config = self.config.get('classification', {})
        result = classify_global_consistency(
            claim_evaluations,
            contradiction_weight=classification_config.get('contradiction_weight', 3.0),
            consistency_threshold=classification_config.get('consistency_threshold', 0.3)
        )
        
        prediction = result.is_consistent
        
        # Generate rationales
        rationales = generate_evidence_rationales(claims, claim_evaluations)
        
        # Run validation checks
        validator = PipelineValidator()
        validation_report = validator.run_full_validation(
            narrative_text=narrative_text,
            backstory_text=backstory_text,
            chunks=chunks,
            claims=claims,
            evidence_mapper=mapper,
            global_result=result
        )
        
        # Log result
        logger.info("\n" + "="*60)
        logger.info(explain_decision(result))
        logger.info(f"\nFINAL PREDICTION: {prediction} ({'CONSISTENT' if prediction else 'INCONSISTENT'})")
        logger.info("="*60)
        
        # Write outputs
        self._write_outputs(
            story_id=story_id,
            prediction=prediction,
            result=result,
            rationales=rationales,
            claims=claims,
            claim_evaluations=claim_evaluations,
            chunks=chunks,
            output_path=output_path,
            csv_output=csv_output,
            detailed_output=detailed_output
        )
        
        # Validate outputs
        output_validation = validate_output_files(output_path, csv_output, detailed_output)
        
        return {
            'story_id': story_id,
            'prediction': prediction,
            'confidence': result.confidence,
            'global_score': result.global_score,
            'num_claims': len(claims),
            'num_chunks': len(chunks),
            'result': result,
            'claims': claims,
            'claim_evaluations': claim_evaluations,
            'evidence_mapper': mapper,
            'validation': validation_report,
            'output_validation': output_validation
        }
    
    def _write_outputs(
        self,
        story_id: str,
        prediction: int,
        result,
        rationales: dict,
        claims: list,
        claim_evaluations: dict,
        chunks: list,
        output_path: Optional[str],
        csv_output: Optional[str],
        detailed_output: Optional[str]
    ):
        """Write all output files."""
        logger.info("\n" + "="*60)
        logger.info("WRITING OUTPUTS")
        logger.info("="*60)
        
        # Binary output
        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w') as f:
                f.write(str(prediction))
            logger.info(f"✓ Binary prediction: {output_path}")
        
        # CSV output
        if csv_output:
            generate_results_csv(
                story_id=story_id,
                prediction=prediction,
                rationales=rationales,
                global_result=result,
                output_path=csv_output
            )
            
            # Validate
            if validate_csv_format(csv_output):
                logger.info(f"✓ CSV output (validated): {csv_output}")
            else:
                logger.warning(f"⚠ CSV output (validation failed): {csv_output}")
        
        # Detailed JSON output
        if detailed_output:
            detailed_file = Path(detailed_output)
            detailed_file.parent.mkdir(parents=True, exist_ok=True)
            
            detailed_data = {
                'story_id': story_id,
                'binary_decision': prediction,
                'global_result': result.to_dict(),
                'claim_evaluations': claim_evaluations,
                'rationales': [r.to_dict() for r in rationales.values()],
                'statistics': {
                    'total_claims': len(claims),
                    'total_chunks': len(chunks),
                    'supported_claims': result.supported_claims,
                    'contradicted_claims': result.contradicted_claims,
                    'neutral_claims': result.neutral_claims,
                    'constrained_claims': result.constrained_claims
                },
                'configuration': self.config
            }
            
            with open(detailed_file, 'w', encoding='utf-8') as f:
                json.dump(detailed_data, f, indent=2, default=str)
            
            logger.info(f"✓ Detailed JSON: {detailed_output}")
        
        logger.info("="*60)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Narrative Consistency Classification Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python run_pipeline.py --narrative story.txt --backstory backstory.txt
  
  # With CSV output
  python run_pipeline.py --narrative story.txt --backstory backstory.txt --csv results.csv
  
  # Full outputs
  python run_pipeline.py --narrative story.txt --backstory backstory.txt \\
      --output prediction.txt --csv results.csv --detailed details.json
  
  # Custom configuration
  python run_pipeline.py --narrative story.txt --backstory backstory.txt \\
      --config custom_config.yaml --story-id my_story
        """
    )
    
    # Required arguments
    parser.add_argument(
        '--narrative',
        type=str,
        required=True,
        help='Path to narrative text file'
    )
    parser.add_argument(
        '--backstory',
        type=str,
        required=True,
        help='Path to backstory text file'
    )
    
    # Optional arguments
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file (default: configs/config.yaml)'
    )
    parser.add_argument(
        '--story-id',
        type=str,
        default=None,
        help='Story identifier (default: narrative filename)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Path to output file for binary prediction'
    )
    parser.add_argument(
        '--csv',
        type=str,
        default=None,
        help='Path to CSV output (story_id, prediction, rationale)'
    )
    parser.add_argument(
        '--detailed',
        type=str,
        default=None,
        help='Path to detailed JSON output'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress informational output (errors only)'
    )
    
    args = parser.parse_args()
    
    # Adjust logging level
    if args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Run pipeline
        runner = PipelineRunner(config_path=args.config)
        
        result = runner.run(
            narrative_path=args.narrative,
            backstory_path=args.backstory,
            output_path=args.output,
            csv_output=args.csv,
            detailed_output=args.detailed,
            story_id=args.story_id
        )
        
        # Print summary
        if not args.quiet:
            print("\n" + "="*60)
            print("PIPELINE COMPLETED SUCCESSFULLY")
            print("="*60)
            print(f"Story ID: {result['story_id']}")
            print(f"Prediction: {result['prediction']} ({'CONSISTENT' if result['prediction'] else 'INCONSISTENT'})")
            print(f"Confidence: {result['confidence']:.1%}")
            print(f"Global Score: {result['global_score']:.3f}")
            print(f"Claims Analyzed: {result['num_claims']}")
            print(f"Chunks Created: {result['num_chunks']}")
            print("="*60)
        
        sys.exit(0)
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
