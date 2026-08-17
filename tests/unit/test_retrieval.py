import pytest
from src.retrieval.sparse import SparseRetriever
from src.retrieval.retriever import UnifiedRetriever

def test_sparse_retriever_indexing():
    sparse = SparseRetriever()
    assert len(sparse.chunks) > 0
    
    # Query something common in policies
    results = sparse.retrieve("KYC proof of identity")
    assert len(results) > 0
    assert "kyc_policy.md" in results[0]["metadata"]["source_path"]

def test_unified_retriever_hybrid():
    retriever = UnifiedRetriever()
    # Force hybrid alpha
    results = retriever.retrieve("Lost credit debit card block reason", limit=2)
    assert len(results) > 0
    assert len(results) <= 2
