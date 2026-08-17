import logging
from typing import List, Dict, Any, Optional
from src.retrieval.dense import DenseRetriever
from src.retrieval.sparse import SparseRetriever
from src.retrieval.hybrid import HybridRetriever
from src.reranking.cross_encoder import CrossEncoderReranker
from config.settings import settings

logger = logging.getLogger(__name__)

class UnifiedRetriever:
    """Orchestrates document search across Dense, Sparse, Hybrid, and Reranking layers."""
    
    def __init__(self):
        # Initialize basic retrievers
        self.dense_retriever = DenseRetriever()
        self.sparse_retriever = SparseRetriever()
        
        # Initialize hybrid retrieval
        self.hybrid_retriever = HybridRetriever(self.dense_retriever, self.sparse_retriever)
        
        # Initialize reranker
        self.reranker = CrossEncoderReranker()
        
        # Configuration settings
        self.top_k = settings.RETRIEVAL_TOP_K
        self.rerank_top_k = settings.RERANK_TOP_K
        self.rerank_enabled = settings.RERANK_ENABLED
        self.similarity_threshold = settings.SIMILARITY_THRESHOLD

    def retrieve(
        self,
        query: str,
        limit: Optional[int] = None,
        filter_dict: Optional[Dict[str, Any]] = None,
        alpha: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform complete search flow: Retrieve -> Rerank -> Score Thresholding.
        
        Args:
            query: User prompt.
            limit: Maximum documents to return.
            filter_dict: Metadata attributes to filter (e.g. {"domain": "kyc"}).
            alpha: Override hybrid alpha setting (0.0 = sparse only, 1.0 = dense only).
            
        Returns:
            A pruned and ranked list of relevant policy chunks.
        """
        search_limit = limit or self.top_k
        if alpha is not None:
            self.hybrid_retriever.alpha = alpha
            
        # 1. Base Retrieval Phase
        # We fetch extra candidates if reranking is enabled
        fetch_limit = search_limit * 3 if self.rerank_enabled else search_limit
        
        logger.info(f"Retrieving policies. Strategy: Hybrid, Query: '{query}', Limit: {fetch_limit}")
        raw_hits = self.hybrid_retriever.retrieve(query, limit=fetch_limit, filter_dict=filter_dict)
        
        # 2. Reranking Phase
        if self.rerank_enabled and raw_hits:
            logger.info("Applying cross-encoder reranking...")
            reranked_hits = self.reranker.rerank(query, raw_hits)
            # Slice down to requested limits
            hits = reranked_hits[:search_limit]
        else:
            hits = raw_hits[:search_limit]
            
        # 3. Score Threshold Pruning
        # Dense search has scores in [0, 1]. Hybrid RRF scores are normalized rank sums.
        # We apply thresholding primarily if using raw dense retrieval or if desired,
        # but to prevent over-pruning under hybrid, we log warning and filter low scores.
        # (For hybrid RRF, score ranges differ, so we apply thresholding cautiously).
        pruned_hits = []
        for hit in hits:
            # Check threshold. If score is low and threshold is strict, we skip.
            # RRF score max for rank 1 is 1/60 ~ 0.016, so threshold 0.3 should not prune RRF results!
            # We only apply threshold if using pure dense retrieval or if score key is above it.
            # Let's check: if 'rerank_score' or 'dense_score' exists we prune, else pass RRF scores.
            score = hit.get("score", 1.0)
            # If the hit came from dense, it's a cosine score. If RRF, it's smaller.
            # Let's bypass strict thresholding for raw RRF scores unless explicitly needed.
            is_rrf = hit.get("metadata", {}).get("chunk_index") is not None and score < 0.1
            if is_rrf or score >= self.similarity_threshold:
                pruned_hits.append(hit)
            else:
                logger.info(f"Pruned hit with low score: {score} for chunk: '{hit['text'][:30]}...'")
                
        # If pruning left nothing, return top 1 to avoid empty RAG inputs on close matches
        if not pruned_hits and hits:
            pruned_hits = [hits[0]]
            
        logger.info(f"Search pipeline returned {len(pruned_hits)} chunks.")
        return pruned_hits
