import os
import logging
from typing import List, Dict, Any

# Force HuggingFace offline mode to avoid remote API query hangs on startup
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from src.reranking.base import BaseReranker
from config.settings import settings

logger = logging.getLogger(__name__)

class CrossEncoderReranker(BaseReranker):
    """Reranks candidates using a SentenceTransformers Cross-Encoder model."""
    
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.enabled = settings.RERANK_ENABLED
        self._model = None

    @property
    def model(self):
        if self._model is None and self.enabled:
            try:
                logger.info(f"Initializing CrossEncoder: {self.model_name}...")
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder(self.model_name)
                logger.info("CrossEncoder successfully initialized.")
            except Exception as e:
                logger.error(f"Failed to load CrossEncoder model {self.model_name}: {e}. Disabling reranking.")
                self.enabled = False
        return self._model

    def rerank(self, query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not chunks or not self.enabled:
            return chunks

        try:
            model = self.model
            if model is None:
                return chunks

            # Build query-chunk pairs
            pairs = [[query, chunk["text"]] for chunk in chunks]
            
            # Predict similarity scores
            scores = model.predict(pairs)
            
            # Assign scores to chunks
            for idx, score in enumerate(scores):
                chunks[idx]["rerank_score"] = float(score)
                
            # Sort by score descending
            reranked_chunks = sorted(chunks, key=lambda x: x["rerank_score"], reverse=True)
            logger.info(f"Reranked {len(chunks)} chunks using {self.model_name}")
            return reranked_chunks
        except Exception as e:
            logger.error(f"Error during reranking: {e}. Returning original ranking.")
            return chunks
