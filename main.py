"""
Character Backstory Causal Validation System.
Determines whether a proposed character backstory can logically and causally
produce the events observed in a full-length novel through constraint-based reasoning.
"""

import argparse
import logging
from pathlib import Path
import yaml
import json

from utils.file_utils import read_text_file
from ingestion.chunker import SemanticChunker
from models.embedding_service import EmbeddingService
from reasoning.claim_decomposer import decompose_backstory
from reasoning.claim_evidence_mapper import create_claim_evidence_mapping
from reasoning.consistency_evaluator import evaluate_all_calls
from reasoning.global_consistency_classifier import classify_global_consistency, explain_decision
from reasoning.evidence_rationale import generate_evidence_rationales
from evaluation.csv_generator import generate_results_csv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def main():
    """Main pipeline execution."""
    parser = argparse.ArgumentParser(
        description='Character Backstory Causal Validator: Analyzes whether a character\'s later actions, decisions, and outcomes can logically arise from a proposed backstory. Checks for deep narrative incompatibilities using constraint-based reasoning over the full novel.'
    )
    parser.add_argument(
        '--narrative',
        type=str,
        required=True,
        help='Path to complete long-form novel text file (100k+ words, ingested without summarization)'
    )
    parser.add_argument(
        '--backstory',
        type=str,
        required=True,
        help='Path to hypothetical character backstory file (will be broken into structured claims)'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='output/prediction.txt',
        help='Path to output file for binary consistency prediction (0=impossible, 1=compatible)'
    )
    parser.add_argument(
        '--detailed-output',
        type=str,
        default=None,
        help='Optional path for detailed JSON output with causal reasoning trace'
    )
    parser.add_argument(
        '--csv-output',
        type=str,
        default=None,
        help='Optional path for CSV output (story_id, prediction, evidence_rationale)'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    logger.info(f"Loading configuration from {args.config}")
    config = load_config(args.config)
    
    # Load input files
    logger.info(f"Loading narrative from {args.narrative}")
    narrative_text = read_text_file(args.narrative)
    
    logger.info(f"Loading backstory from {args.backstory}")
    backstory_text = read_text_file(args.backstory)
    
    # Initialize components
    logger.info("Initializing pipeline components...")
    
    # 1. Chunking
    chunker_config = config.get('chunking', {})
    chunker = SemanticChunker(
        chunk_size=chunker_config.get('chunk_size', 1000),
        overlap=chunker_config.get('overlap', 200),
        preserve_paragraphs=chunker_config.get('preserve_paragraphs', True)
    )
    
    # 2. Embedding service
    model_config = config.get('model', {})
    embedding_service = EmbeddingService(
        model_name=model_config.get('name', 'sentence-transformers/all-MiniLM-L6-v2')
    )
    
    # Execute pipeline
    logger.info("Running consistency classification pipeline...")
    
    # Step 1: Chunk narrative
    logger.info("Step 1: Chunking narrative...")
    story_id = Path(args.narrative).stem
    chunks = chunker.chunk_narrative(narrative_text, story_id)
    logger.info(f"Created {len(chunks)} chunks")
    
    # Step 2: Decompose backstory into claims
    logger.info("Step 2: Decomposing backstory into atomic claims...")
    claims = decompose_backstory(backstory_text, story_id=f"{story_id}_backstory")
    logger.info(f"Extracted {len(claims)} atomic claims")
    
    # Step 3: Map claims to evidence chunks
    logger.info("Step 3: Mapping claims to evidence chunks...")
    retrieval_config = config.get('retrieval', {})
    mapper = create_claim_evidence_mapping(
        claims=claims,
        chunks=chunks,
        embedding_service=embedding_service,
        top_k=retrieval_config.get('top_k', 5),
        relevance_threshold=retrieval_config.get('similarity_threshold', 0.3)
    )
    logger.info(f"Created claim-evidence mapping")
    
    # Step 4: Evaluate consistency for each claim
    logger.info("Step 4: Evaluating claim-level consistency...")
    claim_evaluations = evaluate_all_claims(claims, mapper, embedding_service)
    logger.info(f"Evaluated {len(claim_evaluations)} claims")
    
    # Step 5: Aggregate into global binary decision
    logger.info("Step 5: Aggregating into global binary decision...")
    classification_config = config.get('classification', {})
    result = classify_global_consistency(
        claim_evaluations,
        contradiction_weight=classification_config.get('contradiction_weight', 3.0),
        consistency_threshold=classification_config.get('consistency_threshold', 0.3)
    )
    
    # Binary prediction
    prediction = result.is_consistent
    
    # Write binary output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write(str(prediction))
    
    logger.info(f"\n{explain_decision(result)}")
    logger.info(f"Binary prediction: {prediction}")
    logger.info(f"Output written to {args.output}")
    
    # Optional CSV output
    if args.csv_output:
        # Generate evidence rationales
        rationales = generate_evidence_rationales(claims, claim_evaluations)
        
        # Generate CSV
        generate_results_csv(
            story_id=story_id,
            prediction=prediction,
            rationales=rationales,
            global_result=result,
            output_path=args.csv_output
        )
        logger.info(f"CSV output written to {args.csv_output}")
    
    # Optional detailed output
    if args.detailed_output:
        detailed_path = Path(args.detailed_output)
        detailed_path.parent.mkdir(parents=True, exist_ok=True)
        
        detailed_output = {
            'binary_decision': prediction,
            'global_result': result.to_dict(),
            'claim_evaluations': claim_evaluations,
            'configuration': config,
            'metadata': {
                'narrative_file': args.narrative,
                'backstory_file': args.backstory,
                'total_chunks': len(chunks),
                'total_claims': len(claims)
            }
        }
        
        with open(detailed_path, 'w', encoding='utf-8') as f:
            json.dump(detailed_output, f, indent=2, default=str)
        
        logger.info(f"Detailed output written to {args.detailed_output}")


if __name__ == '__main__':
    main()
    logger.info("Initialized semantic retriever")
    
    # Initialize classifier
    classifier = ConsistencyClassifier(
        embedding_model=embedding_model,
        confidence_threshold=config['classification']['confidence_threshold']
    )
    logger.info("Initialized consistency classifier")
    
    return embedding_model, retriever, classifier


def process_consistency_check(
    narrative: str,
    backstory: str,
    retriever: SemanticRetriever,
    classifier: ConsistencyClassifier
) -> Dict:
    """
    Process narrative and backstory to determine consistency.
    
    Args:
        narrative: The narrative text to check
        backstory: The backstory reference text
        retriever: Semantic retriever for context
        classifier: Consistency classifier
        
    Returns:
        Dictionary with prediction, confidence, and explanation
    """
    logger.info("Processing consistency check...")
    
    # Retrieve relevant backstory segments
    relevant_segments = retriever.retrieve_relevant_context(
        query=narrative,
        context=backstory
    )
    logger.info(f"Retrieved {len(relevant_segments)} relevant segments")
    
    # Classify consistency
    result = classifier.predict_consistency(
        narrative=narrative,
        backstory_segments=relevant_segments
    )
    
    logger.info(f"Prediction: {result['prediction']} (confidence: {result['confidence']:.3f})")
    return result


def main():
    """Main function to run the classification pipeline."""
    parser = argparse.ArgumentParser(
        description="Long-Context NLP Classification System for Narrative Consistency"
    )
    parser.add_argument(
        '--narrative',
        type=str,
        help='Path to narrative text file or direct text input'
    )
    parser.add_argument(
        '--backstory',
        type=str,
        help='Path to backstory text file or direct text input'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Path to save prediction results (optional)'
    )
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        config = load_config(args.config)
        
        # Initialize pipeline components
        embedding_model, retriever, classifier = initialize_pipeline(config)
        
        # Load input data
        narrative, backstory = load_text_data(args.narrative, args.backstory)
        logger.info(f"Loaded narrative ({len(narrative)} chars) and backstory ({len(backstory)} chars)")
        
        # Process consistency check
        result = process_consistency_check(
            narrative=narrative,
            backstory=backstory,
            retriever=retriever,
            classifier=classifier
        )
        
        # Output results
        print("\n" + "="*60)
        print("CONSISTENCY CLASSIFICATION RESULT")
        print("="*60)
        print(f"Prediction: {'CONSISTENT' if result['prediction'] == 1 else 'INCONSISTENT'}")
        print(f"Confidence: {result['confidence']:.2%}")
        if 'explanation' in result:
            print(f"Explanation: {result['explanation']}")
        print("="*60 + "\n")
        
        # Log and optionally save prediction
        log_prediction(result, args.output)
        
        logger.info("Pipeline execution completed successfully")
        return result['prediction']
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
