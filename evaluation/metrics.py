"""
Evaluation metrics and logging utilities.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


def log_prediction(result: Dict, output_path: Optional[str] = None) -> None:
    """
    Log prediction results and optionally save to file.
    
    Args:
        result: Prediction result dictionary
        output_path: Optional path to save results
    """
    # Create log entry
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'prediction': int(result['prediction']),
        'prediction_label': 'CONSISTENT' if result['prediction'] == 1 else 'INCONSISTENT',
        'confidence': float(result['confidence']),
        'explanation': result.get('explanation', ''),
        'weighted_score': float(result.get('weighted_score', 0)),
    }
    
    # Log to console
    logger.info(f"Prediction logged: {log_entry['prediction_label']} ({log_entry['confidence']:.2%})")
    
    # Save to file if path provided
    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(log_entry, f, indent=2)
        
        logger.info(f"Results saved to {output_path}")


def calculate_metrics(predictions: list, ground_truth: list) -> Dict[str, float]:
    """
    Calculate classification metrics.
    
    Args:
        predictions: List of predicted labels
        ground_truth: List of true labels
        
    Returns:
        Dictionary of metrics
    """
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    
    metrics = {
        'accuracy': accuracy_score(ground_truth, predictions),
        'precision': precision_score(ground_truth, predictions),
        'recall': recall_score(ground_truth, predictions),
        'f1': f1_score(ground_truth, predictions)
    }
    
    logger.info(f"Metrics calculated: Accuracy={metrics['accuracy']:.3f}, F1={metrics['f1']:.3f}")
    return metrics
