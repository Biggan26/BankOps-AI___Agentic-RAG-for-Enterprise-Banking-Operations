from typing import List, Dict, Any

class RetrievalMetricsCalculator:
    """Calculates search retrieval metrics: Recall@K, Precision@K, and MRR."""
    
    @staticmethod
    def _normalize(path: str) -> str:
        return path.replace("\\", "/").lower()

    @staticmethod
    def calculate_recall_at_k(retrieved_sources: List[str], expected_source: str, k: int) -> float:
        """Recall@K is 1.0 if the expected document is in the top K retrieved results, else 0.0."""
        norm_expected = RetrievalMetricsCalculator._normalize(expected_source)
        norm_sliced = [RetrievalMetricsCalculator._normalize(src) for src in retrieved_sources[:k]]
        return 1.0 if norm_expected in norm_sliced else 0.0

    @staticmethod
    def calculate_precision_at_k(retrieved_sources: List[str], expected_source: str, k: int) -> float:
        """Precision@K counts what fraction of the top K results match the expected document."""
        if not retrieved_sources:
            return 0.0
        norm_expected = RetrievalMetricsCalculator._normalize(expected_source)
        norm_sliced = [RetrievalMetricsCalculator._normalize(src) for src in retrieved_sources[:k]]
        matches = sum(1 for src in norm_sliced if src == norm_expected)
        return float(matches) / float(len(norm_sliced))

    @staticmethod
    def calculate_mrr(retrieved_sources: List[str], expected_source: str) -> float:
        """Mean Reciprocal Rank (MRR) scores 1/rank of the first matching document."""
        norm_expected = RetrievalMetricsCalculator._normalize(expected_source)
        norm_sources = [RetrievalMetricsCalculator._normalize(src) for src in retrieved_sources]
        for idx, src in enumerate(norm_sources):
            if src == norm_expected:
                return 1.0 / (idx + 1)
        return 0.0
