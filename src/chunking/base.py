from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseChunker(ABC):
    """Base class for all document chunking strategies."""
    
    @abstractmethod
    def chunk(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Split a document text into multiple chunks with metadata.
        
        Args:
            text: The raw text content of the document.
            metadata: Base metadata associated with the document.
            
        Returns:
            A list of dictionaries, where each dict has "text" and "metadata" keys.
        """
        pass
