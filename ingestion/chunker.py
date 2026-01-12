"""
Semantic chunking strategy for long-form narrative texts.
Implements sliding window chunking with paragraph boundary preservation.
"""

import logging
from typing import List, Dict, Optional, Tuple
import re

logger = logging.getLogger(__name__)


class SemanticChunker:
    """
    Chunks long narratives using sliding window with semantic awareness.
    Preserves paragraph boundaries and maintains context overlap.
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        overlap: int = 200,
        preserve_paragraphs: bool = True,
        min_chunk_size: int = 100
    ):
        """
        Initialize the semantic chunker.
        
        Args:
            chunk_size: Target chunk size in words
            overlap: Overlap between chunks in words
            preserve_paragraphs: Whether to preserve paragraph boundaries
            min_chunk_size: Minimum acceptable chunk size
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.preserve_paragraphs = preserve_paragraphs
        self.min_chunk_size = min_chunk_size
        
        if overlap >= chunk_size:
            raise ValueError("Overlap must be smaller than chunk_size")
        
        logger.info(
            f"SemanticChunker initialized: chunk_size={chunk_size}, "
            f"overlap={overlap}, preserve_paragraphs={preserve_paragraphs}"
        )
    
    def chunk_narrative(
        self,
        text: str,
        story_id: str = "unknown"
    ) -> List[Dict[str, any]]:
        """
        Chunk a long narrative into overlapping segments.
        
        Args:
            text: Full narrative text
            story_id: Identifier for the story
            
        Returns:
            List of chunk dictionaries with metadata
        """
        word_count = len(text.split())
        logger.info(f"Chunking narrative '{story_id}' ({word_count:,} words)")
        
        if self.preserve_paragraphs:
            chunks = self._chunk_with_paragraph_boundaries(text, story_id)
        else:
            chunks = self._chunk_sliding_window(text, story_id)
        
        logger.info(f"Created {len(chunks)} chunks for '{story_id}'")
        return chunks
    
    def _chunk_with_paragraph_boundaries(
        self,
        text: str,
        story_id: str
    ) -> List[Dict[str, any]]:
        """
        Chunk text while preserving paragraph boundaries.
        
        Args:
            text: Full text
            story_id: Story identifier
            
        Returns:
            List of chunks with metadata
        """
        # Split into paragraphs (double newline or multiple newlines)
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        logger.debug(f"Split text into {len(paragraphs)} paragraphs")
        
        chunks = []
        current_chunk_paras = []
        current_word_count = 0
        overlap_paras = []
        chunk_index = 0
        
        for i, paragraph in enumerate(paragraphs):
            para_words = len(paragraph.split())
            
            # If single paragraph exceeds chunk size, split it
            if para_words > self.chunk_size * 1.5:
                # Flush current chunk if exists
                if current_chunk_paras:
                    chunk = self._create_chunk(
                        current_chunk_paras,
                        story_id,
                        chunk_index,
                        len(chunks)
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    
                    # Set overlap paragraphs
                    overlap_paras = self._select_overlap_paragraphs(
                        current_chunk_paras,
                        target_overlap_words=self.overlap
                    )
                    current_chunk_paras = overlap_paras.copy()
                    current_word_count = sum(len(p.split()) for p in current_chunk_paras)
                
                # Split large paragraph into sub-chunks
                large_para_chunks = self._split_large_paragraph(
                    paragraph,
                    story_id,
                    chunk_index
                )
                chunks.extend(large_para_chunks)
                chunk_index += len(large_para_chunks)
                
                # Reset for next chunk
                current_chunk_paras = []
                current_word_count = 0
                overlap_paras = []
                continue
            
            # Check if adding this paragraph exceeds chunk size
            if current_word_count + para_words > self.chunk_size and current_chunk_paras:
                # Create chunk from accumulated paragraphs
                chunk = self._create_chunk(
                    current_chunk_paras,
                    story_id,
                    chunk_index,
                    len(chunks)
                )
                chunks.append(chunk)
                chunk_index += 1
                
                # Prepare overlap for next chunk
                overlap_paras = self._select_overlap_paragraphs(
                    current_chunk_paras,
                    target_overlap_words=self.overlap
                )
                
                # Start new chunk with overlap
                current_chunk_paras = overlap_paras.copy()
                current_word_count = sum(len(p.split()) for p in current_chunk_paras)
            
            # Add paragraph to current chunk
            current_chunk_paras.append(paragraph)
            current_word_count += para_words
        
        # Add final chunk if exists
        if current_chunk_paras:
            chunk = self._create_chunk(
                current_chunk_paras,
                story_id,
                chunk_index,
                len(chunks)
            )
            chunks.append(chunk)
        
        return chunks
    
    def _chunk_sliding_window(
        self,
        text: str,
        story_id: str
    ) -> List[Dict[str, any]]:
        """
        Chunk text using simple sliding window (no paragraph awareness).
        
        Args:
            text: Full text
            story_id: Story identifier
            
        Returns:
            List of chunks with metadata
        """
        words = text.split()
        chunks = []
        
        step = self.chunk_size - self.overlap
        num_chunks = max(1, (len(words) - self.overlap) // step)
        
        for i in range(0, len(words), step):
            chunk_words = words[i:i + self.chunk_size]
            
            if len(chunk_words) < self.min_chunk_size and chunks:
                # Merge small final chunk with previous
                break
            
            chunk_text = ' '.join(chunk_words)
            
            chunk = {
                'chunk_id': f"{story_id}_chunk_{len(chunks)}",
                'story_id': story_id,
                'chunk_index': len(chunks),
                'content': chunk_text,
                'word_count': len(chunk_words),
                'char_count': len(chunk_text),
                'start_word_idx': i,
                'end_word_idx': i + len(chunk_words),
                'has_overlap': len(chunks) > 0,
                'overlap_words': self.overlap if len(chunks) > 0 else 0
            }
            
            chunks.append(chunk)
            
            # Stop if we've covered all words
            if i + self.chunk_size >= len(words):
                break
        
        return chunks
    
    def _split_large_paragraph(
        self,
        paragraph: str,
        story_id: str,
        start_index: int
    ) -> List[Dict[str, any]]:
        """
        Split a large paragraph that exceeds chunk size.
        
        Args:
            paragraph: Large paragraph text
            story_id: Story identifier
            start_index: Starting chunk index
            
        Returns:
            List of chunks from the paragraph
        """
        words = paragraph.split()
        chunks = []
        step = self.chunk_size - self.overlap
        
        for i in range(0, len(words), step):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk = {
                'chunk_id': f"{story_id}_chunk_{start_index + len(chunks)}",
                'story_id': story_id,
                'chunk_index': start_index + len(chunks),
                'content': chunk_text,
                'word_count': len(chunk_words),
                'char_count': len(chunk_text),
                'start_word_idx': i,
                'end_word_idx': i + len(chunk_words),
                'has_overlap': len(chunks) > 0,
                'overlap_words': self.overlap if len(chunks) > 0 else 0,
                'from_large_paragraph': True
            }
            
            chunks.append(chunk)
            
            if i + self.chunk_size >= len(words):
                break
        
        return chunks
    
    def _select_overlap_paragraphs(
        self,
        paragraphs: List[str],
        target_overlap_words: int
    ) -> List[str]:
        """
        Select paragraphs from end to use as overlap for next chunk.
        
        Args:
            paragraphs: List of paragraph strings
            target_overlap_words: Target number of overlap words
            
        Returns:
            List of paragraphs for overlap
        """
        overlap_paras = []
        overlap_words = 0
        
        # Take paragraphs from the end
        for para in reversed(paragraphs):
            para_words = len(para.split())
            if overlap_words + para_words <= target_overlap_words * 1.5:
                overlap_paras.insert(0, para)
                overlap_words += para_words
            else:
                break
            
            # Stop if we have enough overlap
            if overlap_words >= target_overlap_words:
                break
        
        return overlap_paras
    
    def _create_chunk(
        self,
        paragraphs: List[str],
        story_id: str,
        chunk_index: int,
        total_chunks_so_far: int
    ) -> Dict[str, any]:
        """
        Create a chunk dictionary from paragraphs.
        
        Args:
            paragraphs: List of paragraph strings
            story_id: Story identifier
            chunk_index: Index of this chunk
            total_chunks_so_far: Number of chunks created so far
            
        Returns:
            Chunk dictionary with metadata
        """
        content = '\n\n'.join(paragraphs)
        word_count = len(content.split())
        
        chunk = {
            'chunk_id': f"{story_id}_chunk_{chunk_index}",
            'story_id': story_id,
            'chunk_index': chunk_index,
            'content': content,
            'word_count': word_count,
            'char_count': len(content),
            'paragraph_count': len(paragraphs),
            'has_overlap': chunk_index > 0,
            'overlap_words': self.overlap if chunk_index > 0 else 0,
            'preserves_paragraphs': True
        }
        
        return chunk
    
    def chunk_multiple_narratives(
        self,
        narratives: List[Dict[str, any]]
    ) -> List[Dict[str, any]]:
        """
        Chunk multiple narratives at once.
        
        Args:
            narratives: List of narrative dictionaries with 'content' and 'story_id'
            
        Returns:
            List of all chunks from all narratives
        """
        all_chunks = []
        
        for narrative in narratives:
            story_id = narrative.get('story_id', 'unknown')
            content = narrative.get('content', '')
            
            chunks = self.chunk_narrative(content, story_id)
            all_chunks.extend(chunks)
        
        logger.info(
            f"Chunked {len(narratives)} narratives into {len(all_chunks)} total chunks"
        )
        
        return all_chunks


def chunk_long_narrative(
    text: str,
    story_id: str = "narrative",
    chunk_size: int = 1000,
    overlap: int = 200,
    preserve_paragraphs: bool = True
) -> List[Dict[str, any]]:
    """
    Convenience function to chunk a single narrative.
    
    Args:
        text: Full narrative text
        story_id: Story identifier
        chunk_size: Target chunk size in words
        overlap: Overlap between chunks in words
        preserve_paragraphs: Whether to preserve paragraph boundaries
        
    Returns:
        List of chunk dictionaries
    """
    chunker = SemanticChunker(
        chunk_size=chunk_size,
        overlap=overlap,
        preserve_paragraphs=preserve_paragraphs
    )
    
    chunks = chunker.chunk_narrative(text, story_id)
    return chunks


def get_chunking_stats(chunks: List[Dict[str, any]]) -> Dict[str, any]:
    """
    Calculate statistics about chunks.
    
    Args:
        chunks: List of chunk dictionaries
        
    Returns:
        Statistics dictionary
    """
    if not chunks:
        return {}
    
    word_counts = [c['word_count'] for c in chunks]
    
    stats = {
        'total_chunks': len(chunks),
        'total_words': sum(word_counts),
        'avg_chunk_size': sum(word_counts) / len(chunks),
        'min_chunk_size': min(word_counts),
        'max_chunk_size': max(word_counts),
        'chunks_with_overlap': sum(1 for c in chunks if c.get('has_overlap', False)),
        'preserves_paragraphs': chunks[0].get('preserves_paragraphs', False)
    }
    
    return stats
