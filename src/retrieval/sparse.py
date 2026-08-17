import re
import logging
from typing import List, Dict, Any, Optional
from rank_bm25 import BM25Okapi
from src.ingestion.loaders import DocumentLoader
from src.ingestion.parsers import DocumentParser
from src.ingestion.cleaners import DocumentCleaner
from src.ingestion.metadata import MetadataExtractor
from src.chunking.recursive import RecursiveCharacterChunker

logger = logging.getLogger(__name__)

def tokenize_text(text: str) -> List[str]:
    """Simple alphanumeric tokenizer."""
    return re.findall(r'\w+', text.lower())

class SparseRetriever:
    """Performs lexical BM25 search over the document chunk corpus."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunks: List[Dict[str, Any]] = []
        self.bm25: Optional[BM25Okapi] = None
        self.build_index()

    def build_index(self):
        """Build BM25 index from local document corpus."""
        logger.info("Building BM25 sparse index...")
        loader = DocumentLoader()
        parser = DocumentParser()
        cleaner = DocumentCleaner()
        meta_extractor = MetadataExtractor()
        chunker = RecursiveCharacterChunker(chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
        
        raw_docs = loader.load()
        processed_chunks = []
        
        for raw_doc in raw_docs:
            try:
                parsed = parser.parse(raw_doc)
                cleaned = cleaner.clean(parsed)
                with_meta = meta_extractor.extract(cleaned)
                chunks = chunker.chunk(with_meta["raw_text"], with_meta["metadata"])
                processed_chunks.extend(chunks)
            except Exception as e:
                logger.error(f"Error parsing document for BM25: {raw_doc.get('filename')}: {e}")
                
        self.chunks = processed_chunks
        
        if not self.chunks:
            logger.warning("BM25 index built with 0 chunks.")
            return

        # Tokenize corpus
        tokenized_corpus = [tokenize_text(ch["text"]) for ch in self.chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)
        logger.info(f"BM25 index successfully built with {len(self.chunks)} chunks.")

    def retrieve(self, query: str, limit: int = 5, filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks lexically.
        
        Returns:
            List of dicts: [{"text": str, "score": float, "metadata": dict}]
        """
        if not query.strip() or not self.bm25 or not self.chunks:
            return []
            
        tokenized_query = tokenize_text(query)
        scores = self.bm25.get_scores(tokenized_query)
        
        # Zip chunks with scores
        candidates = []
        for idx, score in enumerate(scores):
            if score > 0:  # Only include matching candidates
                candidates.append((self.chunks[idx], float(score)))
                
        # Sort by score descending
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        # Apply filters
        results = []
        for chunk, score in candidates:
            # Metadata filter validation
            match = True
            if filter_dict:
                for k, v in filter_dict.items():
                    if chunk["metadata"].get(k) != v:
                        match = False
                        break
            if match:
                results.append({
                    "text": chunk["text"],
                    "score": score,
                    "metadata": chunk["metadata"]
                })
                if len(results) >= limit:
                    break
                    
        logger.info(f"Sparse retrieve returned {len(results)} results for query: '{query}'")
        return results
