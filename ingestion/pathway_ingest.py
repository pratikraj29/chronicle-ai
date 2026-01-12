"""
Pathway-based ingestion for long-form narrative text files.
Reads .txt files from local folder and stores full documents with metadata.
"""

import logging
from pathlib import Path
from typing import Optional

# Try to import Pathway
try:
    import pathway as pw
    PATHWAY_AVAILABLE = True
except (ImportError, AttributeError):
    PATHWAY_AVAILABLE = False
    pw = None

logger = logging.getLogger(__name__)


class NarrativeIngestion:
    """Ingests narrative text files using Pathway framework."""
    
    def __init__(self, data_folder: str = "data/narratives"):
        """
        Initialize the narrative ingestion system.
        
        Args:
            data_folder: Path to folder containing .txt narrative files
        """
        if not PATHWAY_AVAILABLE:
            raise ImportError(
                "Pathway is not available. This module requires the real Pathway package. "
                "Please use the chunker module directly instead."
            )
        
        self.data_folder = Path(data_folder)
        self.data_folder.mkdir(parents=True, exist_ok=True)
        logger.info(f"Narrative ingestion initialized for folder: {self.data_folder}")
    
    def ingest_narratives(self, streaming: bool = False) -> pw.Table:
        """
        Ingest narrative text files using Pathway.
        
        Args:
            streaming: If True, enable streaming mode for real-time ingestion
            
        Returns:
            Pathway Table with narrative data and metadata
        """
        logger.info(f"Starting narrative ingestion from {self.data_folder}")
        
        # Define schema for narrative documents
        class NarrativeSchema(pw.Schema):
            story_id: str
            filename: str
            content: str
            file_path: str
            word_count: int
        
        # Read text files from directory
        # Pathway's fs connector reads files without truncation
        narratives = pw.io.fs.read(
            path=str(self.data_folder),
            format="plaintext",
            mode="streaming" if streaming else "static",
            # Plaintext format ensures full content without truncation
            with_metadata=True
        )
        
        # Transform to add metadata and process content
        narratives = narratives.select(
            raw_content=pw.this.data,
            file_path=pw.this._metadata.path
        )
        
        # Extract filename and create story_id
        narratives = narratives.select(
            pw.this.raw_content,
            pw.this.file_path,
            filename=pw.apply(lambda p: Path(p).name, pw.this.file_path),
            story_id=pw.apply(lambda p: Path(p).stem, pw.this.file_path)
        )
        
        # Decode content and calculate word count
        narratives = narratives.select(
            story_id=pw.this.story_id,
            filename=pw.this.filename,
            content=pw.apply(self._decode_content, pw.this.raw_content),
            file_path=pw.this.file_path
        )
        
        # Add word count metadata
        narratives = narratives.select(
            pw.this.story_id,
            pw.this.filename,
            pw.this.content,
            pw.this.file_path,
            word_count=pw.apply(lambda c: len(c.split()), pw.this.content)
        )
        
        logger.info("Narrative ingestion completed")
        return narratives
    
    @staticmethod
    def _decode_content(raw_bytes: bytes) -> str:
        """
        Decode raw bytes to string, preserving full content.
        
        Args:
            raw_bytes: Raw file content as bytes
            
        Returns:
            Decoded text content
        """
        try:
            # Try UTF-8 first
            return raw_bytes.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback to latin-1 which never fails
            logger.warning("UTF-8 decoding failed, using latin-1")
            return raw_bytes.decode('latin-1')
    
    def ingest_single_file(self, file_path: str) -> dict:
        """
        Ingest a single narrative file (non-Pathway, for direct use).
        
        Args:
            file_path: Path to the narrative text file
            
        Returns:
            Dictionary with story data and metadata
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Ingesting single file: {file_path}")
        
        # Read full content without truncation
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        story_data = {
            'story_id': file_path.stem,
            'filename': file_path.name,
            'content': content,
            'file_path': str(file_path),
            'word_count': len(content.split()),
            'char_count': len(content)
        }
        
        logger.info(
            f"Ingested '{story_data['story_id']}': "
            f"{story_data['word_count']} words, {story_data['char_count']} chars"
        )
        
        return story_data


def create_narrative_pipeline(
    data_folder: str = "data/narratives",
    streaming: bool = False
) -> pw.Table:
    """
    Create a Pathway pipeline for narrative ingestion.
    
    Args:
        data_folder: Path to folder containing narrative files
        streaming: Enable streaming mode
        
    Returns:
        Pathway Table with ingested narratives
    """
    ingestion = NarrativeIngestion(data_folder)
    narratives_table = ingestion.ingest_narratives(streaming=streaming)
    
    logger.info(f"Narrative pipeline created (streaming={streaming})")
    return narratives_table


def ingest_narrative_folder(
    data_folder: str = "data/narratives",
    output_file: Optional[str] = None
) -> pw.Table:
    """
    Ingest all narratives from a folder and optionally write to output.
    
    Args:
        data_folder: Path to folder containing narrative files
        output_file: Optional path to write ingested data
        
    Returns:
        Pathway Table with narratives
    """
    narratives = create_narrative_pipeline(data_folder, streaming=False)
    
    # Optionally write to CSV or JSON for inspection
    if output_file:
        output_path = Path(output_file)
        if output_path.suffix == '.csv':
            pw.io.csv.write(narratives, str(output_path))
            logger.info(f"Narratives written to CSV: {output_path}")
        elif output_path.suffix == '.json':
            pw.io.jsonlines.write(narratives, str(output_path))
            logger.info(f"Narratives written to JSON Lines: {output_path}")
    
    return narratives


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example: Ingest narratives from data/narratives folder
    narratives = ingest_narrative_folder(
        data_folder="data/narratives",
        output_file="data/ingested_narratives.jsonl"
    )
    
    # Run the Pathway computation
    pw.run()
    
    print("Narrative ingestion complete!")
