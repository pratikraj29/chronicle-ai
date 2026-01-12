"""
File utilities for robust text file reading with encoding detection.
"""

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def read_text_file(file_path: str, fallback_encodings: Optional[list] = None) -> str:
    """
    Read a text file with automatic encoding detection and fallback.
    
    Common issue: Windows files often use cp1252/windows-1252 encoding
    which includes characters like smart quotes (0x92) that aren't valid UTF-8.
    
    Args:
        file_path: Path to the text file
        fallback_encodings: List of encodings to try. Defaults to common ones.
        
    Returns:
        Content of the file as string
        
    Raises:
        Exception: If file cannot be read with any encoding
    """
    if fallback_encodings is None:
        # Common encodings, ordered by likelihood
        fallback_encodings = [
            'utf-8',
            'utf-8-sig',  # UTF-8 with BOM
            'cp1252',     # Windows Western European
            'windows-1252',  # Same as cp1252
            'latin-1',    # ISO-8859-1
            'iso-8859-1',
            'ascii'
        ]
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Try each encoding
    for encoding in fallback_encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            
            # If we succeeded with a non-UTF-8 encoding, log it
            if encoding not in ['utf-8', 'utf-8-sig']:
                logger.info(f"File {file_path.name} read using {encoding} encoding (not UTF-8)")
            
            return content
            
        except (UnicodeDecodeError, LookupError) as e:
            # LookupError: unknown encoding
            # UnicodeDecodeError: encoding failed
            if encoding == fallback_encodings[-1]:
                # Last encoding failed
                logger.error(f"Failed to read {file_path} with any encoding")
                raise Exception(
                    f"Could not read file {file_path} with any of these encodings: "
                    f"{', '.join(fallback_encodings)}. Original error: {str(e)}"
                )
            continue
    
    # Should never reach here
    raise Exception(f"Unexpected error reading {file_path}")


def read_text_file_with_errors_handling(file_path: str, encoding: str = 'utf-8') -> str:
    """
    Read text file with error handling that replaces invalid characters.
    
    This is more permissive but may replace invalid characters with �.
    Use read_text_file() for automatic encoding detection instead.
    
    Args:
        file_path: Path to the text file
        encoding: Encoding to use (default: utf-8)
        
    Returns:
        Content of the file as string
    """
    try:
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            content = f.read()
        
        if '�' in content:
            logger.warning(
                f"File {Path(file_path).name} contained invalid characters that were replaced. "
                f"Consider using cp1252 or latin-1 encoding."
            )
        
        return content
        
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        raise
