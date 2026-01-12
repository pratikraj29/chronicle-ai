"""
CSV results generator for hackathon submission.
Generates results.csv with columns: story_id, prediction, rationale.
"""

import logging
import csv
from pathlib import Path
from typing import List, Dict, Optional

from reasoning.global_consistency_classifier import GlobalConsistencyResult
from reasoning.evidence_rationale import EvidenceRationale

logger = logging.getLogger(__name__)


class ResultsCSVGenerator:
    """
    Generates CSV file with hackathon submission format.
    Columns: story_id, prediction, rationale
    """
    
    def __init__(self, output_path: str = "results.csv"):
        """
        Initialize CSV generator.
        
        Args:
            output_path: Path to output CSV file
        """
        self.output_path = Path(output_path)
        logger.info(f"ResultsCSVGenerator initialized (output: {self.output_path})")
    
    def generate_csv(
        self,
        story_id: str,
        prediction: int,
        rationales: Dict[str, EvidenceRationale],
        global_result: Optional[GlobalConsistencyResult] = None
    ) -> None:
        """
        Generate CSV file for a single story.
        
        Args:
            story_id: Story identifier
            prediction: Binary prediction (0 or 1)
            rationales: Dictionary of evidence rationales
            global_result: Optional global consistency result
        """
        # Select best rationale to include
        rationale_text = self._select_best_rationale(
            rationales,
            prediction,
            global_result
        )
        
        # Ensure parent directory exists
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write CSV
        with open(self.output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow(['story_id', 'prediction', 'rationale'])
            
            # Data row
            writer.writerow([story_id, prediction, rationale_text])
        
        logger.info(f"Generated results.csv for story '{story_id}' with prediction {prediction}")
    
    def generate_csv_batch(
        self,
        results: List[Dict]
    ) -> None:
        """
        Generate CSV file for multiple stories.
        
        Args:
            results: List of result dictionaries with keys:
                    'story_id', 'prediction', 'rationales', 'global_result'
        """
        # Ensure parent directory exists
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow(['story_id', 'prediction', 'rationale'])
            
            # Data rows
            for result in results:
                story_id = result['story_id']
                prediction = result['prediction']
                rationales = result.get('rationales', {})
                global_result = result.get('global_result')
                
                rationale_text = self._select_best_rationale(
                    rationales,
                    prediction,
                    global_result
                )
                
                writer.writerow([story_id, prediction, rationale_text])
        
        logger.info(f"Generated results.csv for {len(results)} stories")
    
    def _select_best_rationale(
        self,
        rationales: Dict[str, EvidenceRationale],
        prediction: int,
        global_result: Optional[GlobalConsistencyResult] = None
    ) -> str:
        """
        Select the best rationale to include in CSV.
        
        Args:
            rationales: Dictionary of evidence rationales
            prediction: Binary prediction (0 or 1)
            global_result: Optional global consistency result
            
        Returns:
            Rationale text string
        """
        if not rationales:
            # No rationales - use global reasoning if available
            if global_result:
                return global_result.reasoning[:200]  # Truncate if needed
            return "No evidence found."
        
        # If prediction is inconsistent (0), prioritize contradicting evidence
        # If prediction is consistent (1), prioritize supporting evidence
        preferred_type = 'contradict' if prediction == 0 else 'support'
        
        # Filter by preferred type
        preferred = {
            k: v for k, v in rationales.items()
            if v.rationale_type == preferred_type
        }
        
        # If no preferred type, use all rationales
        candidates = preferred if preferred else rationales
        
        # Select rationale with highest absolute consistency score
        best_rationale = max(
            candidates.values(),
            key=lambda r: abs(r.consistency_score)
        )
        
        # Return the excerpt (already 1-2 lines)
        return best_rationale.excerpt
    
    def append_to_csv(
        self,
        story_id: str,
        prediction: int,
        rationale_text: str
    ) -> None:
        """
        Append a single row to existing CSV.
        
        Args:
            story_id: Story identifier
            prediction: Binary prediction (0 or 1)
            rationale_text: Rationale text
        """
        # Check if file exists
        file_exists = self.output_path.exists()
        
        # Ensure parent directory exists
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.output_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header if file is new
            if not file_exists:
                writer.writerow(['story_id', 'prediction', 'rationale'])
            
            # Write data row
            writer.writerow([story_id, prediction, rationale_text])
        
        logger.info(f"Appended result for story '{story_id}' to {self.output_path}")


def generate_results_csv(
    story_id: str,
    prediction: int,
    rationales: Dict[str, EvidenceRationale],
    global_result: Optional[GlobalConsistencyResult] = None,
    output_path: str = "results.csv"
) -> None:
    """
    Convenience function to generate results CSV.
    
    Args:
        story_id: Story identifier
        prediction: Binary prediction (0 or 1)
        rationales: Dictionary of evidence rationales
        global_result: Optional global consistency result
        output_path: Path to output CSV file
    """
    generator = ResultsCSVGenerator(output_path)
    generator.generate_csv(story_id, prediction, rationales, global_result)


def generate_results_csv_batch(
    results: List[Dict],
    output_path: str = "results.csv"
) -> None:
    """
    Convenience function to generate results CSV for multiple stories.
    
    Args:
        results: List of result dictionaries
        output_path: Path to output CSV file
    """
    generator = ResultsCSVGenerator(output_path)
    generator.generate_csv_batch(results)


def validate_csv_format(csv_path: str) -> bool:
    """
    Validate that CSV matches expected format.
    
    Args:
        csv_path: Path to CSV file
        
    Returns:
        True if valid, False otherwise
    """
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            # Check headers
            expected_headers = {'story_id', 'prediction', 'rationale'}
            if set(reader.fieldnames) != expected_headers:
                logger.error(
                    f"Invalid headers. Expected {expected_headers}, "
                    f"got {set(reader.fieldnames)}"
                )
                return False
            
            # Check each row
            for i, row in enumerate(reader, 1):
                # Check prediction is 0 or 1
                try:
                    pred = int(row['prediction'])
                    if pred not in [0, 1]:
                        logger.error(f"Row {i}: prediction must be 0 or 1, got {pred}")
                        return False
                except ValueError:
                    logger.error(f"Row {i}: prediction must be integer")
                    return False
                
                # Check fields are not empty
                if not row['story_id'].strip():
                    logger.error(f"Row {i}: story_id is empty")
                    return False
                
                if not row['rationale'].strip():
                    logger.error(f"Row {i}: rationale is empty")
                    return False
        
        logger.info(f"CSV validation passed: {csv_path}")
        return True
        
    except Exception as e:
        logger.error(f"CSV validation failed: {str(e)}")
        return False


def print_csv_preview(csv_path: str, num_rows: int = 5) -> None:
    """
    Print preview of CSV file.
    
    Args:
        csv_path: Path to CSV file
        num_rows: Number of rows to preview
    """
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        print(f"\nCSV Preview: {csv_path}")
        print("=" * 80)
        print(f"{'story_id':<15} {'pred':<5} {'rationale':<60}")
        print("-" * 80)
        
        for i, row in enumerate(reader):
            if i >= num_rows:
                break
            
            story_id = row['story_id'][:14]
            pred = row['prediction']
            rationale = row['rationale'][:57] + "..." if len(row['rationale']) > 60 else row['rationale']
            
            print(f"{story_id:<15} {pred:<5} {rationale:<60}")
        
        print("=" * 80)
