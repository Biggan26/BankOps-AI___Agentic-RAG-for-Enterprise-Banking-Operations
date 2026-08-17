from typing import List, Dict, Any
from src.chunking.base import BaseChunker

class RecursiveCharacterChunker(BaseChunker):
    """Splits text recursively using separators like double newlines, single newlines, and spaces."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", " ", ""]

    def chunk(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not text:
            return []

        chunks = []
        raw_splits = self._split_text(text, self.separators, self.chunk_size)
        
        # Merge splits to form chunks of self.chunk_size with overlap
        current_chunk = []
        current_size = 0
        
        for split in raw_splits:
            split_len = len(split)
            if current_size + split_len > self.chunk_size and current_chunk:
                # Flush current chunk
                chunk_text = "".join(current_chunk).strip()
                if chunk_text:
                    # Create new dict with copied metadata to prevent references sharing
                    chunk_meta = metadata.copy()
                    chunk_meta["chunk_length"] = len(chunk_text)
                    chunks.append({"text": chunk_text, "metadata": chunk_meta})
                
                # Rebuild current chunk respecting overlap
                # Simplified overlap: grab last few splits if size permits
                overlap_size = 0
                overlap_chunk = []
                for s in reversed(current_chunk):
                    if overlap_size + len(s) <= self.chunk_overlap:
                        overlap_chunk.insert(0, s)
                        overlap_size += len(s)
                    else:
                        break
                current_chunk = overlap_chunk
                current_size = overlap_size
            
            current_chunk.append(split)
            current_size += split_len
            
        # Add remaining chunk if any
        if current_chunk:
            chunk_text = "".join(current_chunk).strip()
            if chunk_text:
                chunk_meta = metadata.copy()
                chunk_meta["chunk_length"] = len(chunk_text)
                chunks.append({"text": chunk_text, "metadata": chunk_meta})
                
        # Add index numbers
        for idx, ch in enumerate(chunks):
            ch["metadata"]["chunk_index"] = idx
            
        return chunks

    def _split_text(self, text: str, separators: List[str], max_size: int) -> List[str]:
        """Recursive splitting logic."""
        if len(text) <= max_size or not separators:
            return [text]
            
        separator = separators[0]
        splits = []
        
        if separator in text:
            parts = text.split(separator)
            for i, part in enumerate(parts):
                # Put the separator back for non-last elements, except for empty separator
                if i < len(parts) - 1 and separator:
                    part += separator
                splits.extend(self._split_text(part, separators[1:], max_size))
        else:
            splits.extend(self._split_text(text, separators[1:], max_size))
            
        return splits
