import logging
from typing import List, Dict, Any, Optional
from src.embeddings.provider import get_embedding_provider
from src.vectorstore.qdrant import QdrantVectorStore
from config.settings import settings

logger = logging.getLogger(__name__)

class DenseRetriever:
    """Performs semantic vector search against the Qdrant database."""
    
    def __init__(self, embedding_provider=None, vector_store=None):
        self.embedding_provider = embedding_provider or get_embedding_provider()
        self.vector_store = vector_store or QdrantVectorStore()
        self.collection_name = settings.QDRANT_COLLECTION

    def retrieve(self, query: str, limit: int = 5, filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks semantically.
        
        Returns:
            List of dicts: [{"text": str, "score": float, "metadata": dict}]
        """
        if not query.strip():
            return []
            
        try:
            # Generate query embedding vector
            query_vector = self.embedding_provider.embed_query(query)
            
            # Query vector store
            hits = self.vector_store.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                filter_dict=filter_dict
            )
            logger.info(f"Dense retrieve returned {len(hits)} results for query: '{query}'")
            return hits
        except Exception as e:
            logger.error(f"Error during dense retrieval: {e}")
            return []
