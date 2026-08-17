import os
import hashlib
import logging
from typing import List

# Force HuggingFace offline mode to avoid remote API query hangs on startup
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from src.embeddings.base import BaseEmbeddingProvider
from config.settings import settings

logger = logging.getLogger(__name__)

class LocalEmbeddingProvider(BaseEmbeddingProvider):
    """Generates embeddings locally using SentenceTransformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            logger.info(f"Initializing SentenceTransformer: {self.model_name}...")
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
            logger.info("SentenceTransformer initialized.")
        return self._model

    def embed_query(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(texts).tolist()

    def get_dimension(self) -> int:
        return 384  # all-MiniLM-L6-v2 dimension


class GeminiEmbeddingProvider(BaseEmbeddingProvider):
    """Generates embeddings using Gemini API."""
    
    def __init__(self, model_name: str = "models/text-embedding-004"):
        self.model_name = model_name
        self.api_key = settings.GEMINI_API_KEY
        self._client = None
        
        if not self.api_key:
            logger.warning("Gemini API key missing. GeminiEmbeddingProvider will fail if used.")

    @property
    def client(self):
        if self._client is None:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._client = genai
        return self._client

    def embed_query(self, text: str) -> List[float]:
        response = self.client.embed_content(
            model=self.model_name,
            content=text,
            task_type="retrieval_query"
        )
        return response['embedding']

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        response = self.client.embed_content(
            model=self.model_name,
            contents=texts,
            task_type="retrieval_document"
        )
        return response['embedding']

    def get_dimension(self) -> int:
        return 768  # text-embedding-004 default dimension


class MockEmbeddingProvider(BaseEmbeddingProvider):
    """Generates deterministic dummy embeddings based on text hashes."""
    
    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    def _hash_to_vector(self, text: str) -> List[float]:
        # Hash text to a seed
        hash_digest = hashlib.md5(text.encode('utf-8')).digest()
        # Seed pseudo-random generator with hash values
        import random
        seed = int.from_bytes(hash_digest, byteorder='big') % 2**32
        rng = random.Random(seed)
        # Create standard normal distribution vector and normalize it
        vector = [rng.gauss(0, 1) for _ in range(self.dimension)]
        norm = sum(x*x for x in vector)**0.5
        if norm > 0:
            vector = [x/norm for x in vector]
        return vector

    def embed_query(self, text: str) -> List[float]:
        return self._hash_to_vector(text)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_to_vector(t) for t in texts]

    def get_dimension(self) -> int:
        return self.dimension


def get_embedding_provider() -> BaseEmbeddingProvider:
    """Factory to retrieve configured embedding provider."""
    provider_type = settings.EMBEDDING_PROVIDER.lower()
    
    if provider_type == "gemini" and settings.GEMINI_API_KEY:
        try:
            return GeminiEmbeddingProvider()
        except Exception as e:
            logger.error(f"Failed to initialize Gemini embedding: {e}. Falling back to local.")
            
    if provider_type == "local" or (provider_type == "gemini" and not settings.GEMINI_API_KEY):
        try:
            return LocalEmbeddingProvider(model_name=settings.EMBEDDING_MODEL_NAME)
        except Exception as e:
            logger.error(f"Failed to load local embeddings model: {e}. Falling back to Mock.")
            
    return MockEmbeddingProvider()
