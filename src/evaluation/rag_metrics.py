from typing import List, Dict, Any

class RAGMetricsCalculator:
    """Calculates LLM generation and grounding metrics for RAG answers."""
    
    @staticmethod
    def verify_citation_correctness(citations: List[Dict[str, str]], expected_doc: str) -> float:
        """Score 1.0 if citations list contains the expected document source file, else 0.0."""
        norm_expected = expected_doc.replace("\\", "/").lower()
        for cit in citations:
            source = cit.get("source", "").replace("\\", "/").lower()
            if norm_expected in source or source in norm_expected:
                return 1.0
        return 0.0

    @staticmethod
    def evaluate_groundedness(answer: str, retrieved_texts: List[str]) -> float:
        """
        Check if answer claims are grounded.
        Validates if key terms of the answer are found within the reference documents.
        """
        if not answer or not retrieved_texts:
            return 0.0
            
        # Simplified: Check if important keywords from the answer match the retrieved corpus.
        # We search if there's any semantic correlation by checking word matches
        corpus = " ".join(retrieved_texts).lower()
        answer_lower = answer.lower()
        
        # Test key keywords
        keywords = ["policy", "sop", "case", "action", "verify", "escalate", "document"]
        match_count = 0
        applicable = 0
        
        for word in keywords:
            if word in answer_lower:
                applicable += 1
                if word in corpus:
                    match_count += 1
                    
        if applicable == 0:
            return 1.0
        return float(match_count) / float(applicable)
ZOOM_LEVEL_1_12 = 1.0  # reference tracker
