import logging
from typing import List, Dict, Any, Optional
from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever
from config.settings import settings

logger = logging.getLogger(__name__)

class HybridRetriever:
    """Combines Dense and Sparse retrieval results using Reciprocal Rank Fusion (RRF)."""
    
    def __init__(self, dense_retriever: DenseRetriever, sparse_retriever: SparseRetriever):
        self.dense = dense_retriever
        self.sparse = sparse_retriever
        self.alpha = settings.HYBRID_ALPHA
        self.rrf_k = 60  # RRF rank constant

    def retrieve(self, query: str, limit: int = 5, filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Perform hybrid retrieval combining dense and sparse hits.
        
        Returns:
            Ranked list of fused chunks.
        """
        # Fetch results from both search systems
        # We query with slightly larger limits to allow merging overlapping documents
        query_limit = limit * 2
        
        dense_results = self.dense.retrieve(query, limit=query_limit, filter_dict=filter_dict)
        sparse_results = self.sparse.retrieve(query, limit=query_limit, filter_dict=filter_dict)
        
        if not dense_results:
            return sparse_results[:limit]
        if not sparse_results:
            return dense_results[:limit]
            
        # Perform Reciprocal Rank Fusion (RRF)
        fused_scores = {}
        chunk_lookup = {}
        
        # 1. Rank Dense Results
        for rank, hit in enumerate(dense_results):
            # Create a unique key for the chunk
            meta = hit["metadata"]
            chunk_key = f"{meta.get('source_path')}_ch_{meta.get('chunk_index', rank)}"
            
            chunk_lookup[chunk_key] = hit
            # Dense score contribution
            fused_scores[chunk_key] = self.alpha * (1.0 / (self.rrf_k + rank + 1))
            
        # 2. Rank Sparse Results
        for rank, hit in enumerate(sparse_results):
            meta = hit["metadata"]
            chunk_key = f"{meta.get('source_path')}_ch_{meta.get('chunk_index', rank)}"
            
            if chunk_key not in chunk_lookup:
                chunk_lookup[chunk_key] = hit
                fused_scores[chunk_key] = 0.0
                
            # Sparse score contribution
            fused_scores[chunk_key] += (1.0 - self.alpha) * (1.0 / (self.rrf_k + rank + 1))
            
        # 3. Sort Fused Candidates by score descending
        sorted_keys = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build final hit list
        fused_results = []
        for chunk_key, score in sorted_keys[:limit]:
            original_hit = chunk_lookup[chunk_key]
            fused_results.append({
                "text": original_hit["text"],
                "score": score,
                "metadata": original_hit["metadata"]
            })
            
        logger.info(f"Hybrid retrieval returned {len(fused_results)} results for query: '{query}'")
        return fused_results
