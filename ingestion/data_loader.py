"""
Data loading utilities for narrative text and backstory.
"""

import logging
from pathlib import Path
from typing import Tuple
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.file_utils import read_text_file

logger = logging.getLogger(__name__)


def load_text_data(narrative_input: str, backstory_input: str) -> Tuple[str, str]:
    """
    Load narrative and backstory text from files or direct input.
    
    Args:
        narrative_input: File path or direct text for narrative
        backstory_input: File path or direct text for backstory
        
    Returns:
        Tuple of (narrative_text, backstory_text)
    """
    narrative = _load_text(narrative_input, "narrative")
    backstory = _load_text(backstory_input, "backstory")
    
    return narrative, backstory


def _load_text(input_data: str, data_type: str) -> str:
    """
    Load text from file or return direct input.
    
    Args:
        input_data: File path or direct text
        data_type: Type of data (for logging)
        
    Returns:
        Text content
    """
    if input_data is None:
        raise ValueError(f"{data_type} input is required")
    
    # Check if input is a file path
    input_path = Path(input_data)
    if input_path.exists() and input_path.is_file():
        logger.info(f"Loading {data_type} from file: {input_data}")
        text = read_text_file(str(input_path))
    else:
        # Treat as direct text input
        logger.info(f"Using direct text input for {data_type}")
        text = input_data
    
    if not text.strip():
        raise ValueError(f"{data_type} text is empty")
    
    return text.strip()
