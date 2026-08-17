from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseReranker(ABC):
    """Abstract base class for chunk reranking layers."""
    
    @abstractmethod
    def rerank(self, query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Score and resort retrieved chunks based on relevance to the query.
        
        Args:
            query: The user's query string.
            chunks: A list of retrieved chunk dicts (each containing 'text' and 'metadata').
            
        Returns:
            A list of reranked chunk dicts, sorted by relevance score descending.
        """
        pass
