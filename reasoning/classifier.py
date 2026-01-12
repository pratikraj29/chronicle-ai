"""
Consistency classifier for narrative-backstory alignment.
"""

import logging
from typing import List, Dict

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from models.embedder import EmbeddingModel

logger = logging.getLogger(__name__)


class ConsistencyClassifier:
    """Binary classifier for narrative consistency with backstory."""
    
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        confidence_threshold: float = 0.8
    ):
        """
        Initialize the consistency classifier.
        
        Args:
            embedding_model: Embedding model for encoding texts
            confidence_threshold: Threshold for high-confidence predictions
        """
        self.embedding_model = embedding_model
        self.confidence_threshold = confidence_threshold
    
    def predict_consistency(
        self,
        narrative: str,
        backstory_segments: List[Dict[str, any]]
    ) -> Dict[str, any]:
        """
        Predict if narrative is consistent with backstory.
        
        Args:
            narrative: Narrative text to check
            backstory_segments: Retrieved relevant backstory segments
            
        Returns:
            Dictionary with prediction, confidence, and explanation
        """
        if not backstory_segments:
            logger.warning("No relevant backstory segments found")
            return {
                'prediction': 0,  # Inconsistent by default if no context
                'confidence': 0.5,
                'explanation': 'No relevant backstory segments found'
            }
        
        # Encode narrative
        narrative_embedding = self.embedding_model.encode(narrative)
        
        # Calculate average similarity with backstory segments
        similarities = []
        for segment in backstory_segments:
            segment_embedding = self.embedding_model.encode(segment['text'])
            sim = cosine_similarity(
                narrative_embedding.reshape(1, -1),
                segment_embedding.reshape(1, -1)
            )[0][0]
            similarities.append(sim)
        
        # Aggregate similarity scores
        avg_similarity = np.mean(similarities)
        max_similarity = np.max(similarities)
        weighted_score = 0.6 * avg_similarity + 0.4 * max_similarity
        
        # Make binary prediction
        # Higher similarity = more consistent
        prediction = 1 if weighted_score >= 0.65 else 0
        confidence = float(weighted_score)
        
        # Generate explanation
        explanation = self._generate_explanation(
            prediction,
            confidence,
            backstory_segments,
            similarities
        )
        
        logger.info(
            f"Consistency prediction: {prediction} "
            f"(confidence: {confidence:.3f}, weighted_score: {weighted_score:.3f})"
        )
        
        return {
            'prediction': prediction,
            'confidence': confidence,
            'explanation': explanation,
            'weighted_score': weighted_score,
            'segment_scores': similarities
        }
    
    def _generate_explanation(
        self,
        prediction: int,
        confidence: float,
        segments: List[Dict[str, any]],
        similarities: List[float]
    ) -> str:
        """Generate human-readable explanation for prediction."""
        status = "CONSISTENT" if prediction == 1 else "INCONSISTENT"
        conf_level = "high" if confidence >= self.confidence_threshold else "moderate"
        
        most_similar_idx = np.argmax(similarities)
        most_similar_score = similarities[most_similar_idx]
        
        explanation = (
            f"Classification: {status} with {conf_level} confidence. "
            f"Strongest alignment (score: {most_similar_score:.3f}) found with backstory segment. "
            f"Analyzed {len(segments)} relevant context segments."
        )
        
        return explanation
