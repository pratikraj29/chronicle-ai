"""
Batch ingestion utilities for processing multiple narrative files.
Complements Pathway streaming with batch processing capabilities.
"""

import logging
from pathlib import Path
from typing import List, Dict, Optional
import json

logger = logging.getLogger(__name__)


class BatchNarrativeLoader:
    """
    Batch loader for narrative text files.
    Useful for non-streaming scenarios and preprocessing.
    """
    
    def __init__(self, data_folder: str = "data/narratives"):
        """
        Initialize batch loader.
        
        Args:
            data_folder: Path to folder containing narrative files
        """
        self.data_folder = Path(data_folder)
        self.data_folder.mkdir(parents=True, exist_ok=True)
    
    def load_all_narratives(
        self,
        file_pattern: str = "*.txt",
        max_files: Optional[int] = None
    ) -> List[Dict[str, any]]:
        """
        Load all narrative files from folder.
        
        Args:
            file_pattern: Glob pattern for files to load
            max_files: Maximum number of files to load (None for all)
            
        Returns:
            List of narrative dictionaries with full content
        """
        txt_files = sorted(self.data_folder.glob(file_pattern))
        
        if max_files:
            txt_files = txt_files[:max_files]
        
        logger.info(f"Loading {len(txt_files)} narrative files from {self.data_folder}")
        
        narratives = []
        for file_path in txt_files:
            narrative = self._load_single_narrative(file_path)
            narratives.append(narrative)
        
        total_words = sum(n['word_count'] for n in narratives)
        logger.info(
            f"Loaded {len(narratives)} narratives "
            f"({total_words:,} total words, no truncation)"
        )
        
        return narratives
    
    def _load_single_narrative(self, file_path: Path) -> Dict[str, any]:
        """
        Load a single narrative file with full content.
        
        Args:
            file_path: Path to narrative file
            
        Returns:
            Dictionary with narrative data
        """
        # Read entire file without any truncation
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            full_content = f.read()
        
        # Extract metadata
        narrative = {
            'story_id': file_path.stem,
            'filename': file_path.name,
            'content': full_content,  # Full text, no truncation
            'file_path': str(file_path.absolute()),
            'word_count': len(full_content.split()),
            'char_count': len(full_content),
            'line_count': full_content.count('\n') + 1
        }
        
        logger.debug(
            f"Loaded {narrative['story_id']}: "
            f"{narrative['word_count']} words, {narrative['char_count']} chars"
        )
        
        return narrative
    
    def save_narratives_metadata(
        self,
        narratives: List[Dict[str, any]],
        output_path: str = "data/narratives_metadata.json"
    ) -> None:
        """
        Save narratives metadata to JSON file.
        
        Args:
            narratives: List of narrative dictionaries
            output_path: Path to save metadata
        """
        metadata = [
            {
                'story_id': n['story_id'],
                'filename': n['filename'],
                'file_path': n['file_path'],
                'word_count': n['word_count'],
                'char_count': n['char_count'],
                'line_count': n['line_count']
            }
            for n in narratives
        ]
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Saved metadata for {len(narratives)} narratives to {output_path}")


def load_narratives_from_folder(
    folder_path: str = "data/narratives",
    file_pattern: str = "*.txt"
) -> List[Dict[str, any]]:
    """
    Convenience function to load all narratives from a folder.
    
    Args:
        folder_path: Path to narratives folder
        file_pattern: Pattern for files to load
        
    Returns:
        List of narrative dictionaries with full content
    """
    loader = BatchNarrativeLoader(folder_path)
    narratives = loader.load_all_narratives(file_pattern)
    return narratives
