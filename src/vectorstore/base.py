from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseVectorStore(ABC):
    """Abstract base class for vector databases."""
    
    @abstractmethod
    def create_collection(self, collection_name: str, vector_size: int) -> None:
        """Create a new collection if it does not already exist."""
        pass
        
    @abstractmethod
    def upsert_chunks(self, collection_name: str, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> None:
        """Upload a list of chunk texts, payload metadata, and their corresponding embeddings."""
        pass
        
    @abstractmethod
    def search(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for nearest neighbors in the vector store.
        
        Returns:
            A list of dicts with keys: "text", "score", and "metadata".
        """
        pass
        
    @abstractmethod
    def delete_collection(self, collection_name: str) -> None:
        """Delete/drop the collection."""
        pass
