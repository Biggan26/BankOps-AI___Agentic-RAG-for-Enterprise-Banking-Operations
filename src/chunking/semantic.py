import re
import numpy as np
from typing import List, Dict, Any, Optional
from src.chunking.base import BaseChunker

class SemanticChunker(BaseChunker):
    """
    Groups sentences into chunks based on semantic similarity.
    Calculates cosine similarity between sentence embeddings and splits at local minima.
    """
    
    def __init__(self, embedding_model=None, similarity_threshold: float = 0.5, max_chunk_size: int = 1000):
        self.embedding_model = embedding_model
        self.similarity_threshold = similarity_threshold
        self.max_chunk_size = max_chunk_size

    def chunk(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not text:
            return []

        # Split text into sentences using simple regex
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return []
            
        # Fallback to paragraph or size-based chunking if no embedding model is available
        if not self.embedding_model or len(sentences) <= 1:
            return self._fallback_chunk(sentences, metadata)

        try:
            # Generate embeddings for each sentence
            embeddings = [self.embedding_model.embed_query(s) for s in sentences]
            
            # Calculate cosine similarities between consecutive sentences
            similarities = []
            for i in range(len(embeddings) - 1):
                emb1 = np.array(embeddings[i])
                emb2 = np.array(embeddings[i+1])
                norm1 = np.linalg.norm(emb1)
                norm2 = np.linalg.norm(emb2)
                if norm1 > 0 and norm2 > 0:
                    cos_sim = np.dot(emb1, emb2) / (norm1 * norm2)
                else:
                    cos_sim = 0.0
                similarities.append(cos_sim)
                
            chunks = []
            current_chunk_sentences = [sentences[0]]
            current_chunk_len = len(sentences[0])
            
            for i, sim in enumerate(similarities):
                next_sentence = sentences[i+1]
                # Check split conditions:
                # 1. Similarity is below threshold
                # 2. Or adding the next sentence exceeds maximum chunk size
                if sim < self.similarity_threshold or (current_chunk_len + len(next_sentence) > self.max_chunk_size):
                    chunk_text = " ".join(current_chunk_sentences).strip()
                    if chunk_text:
                        chunk_meta = metadata.copy()
                        chunk_meta["chunk_length"] = len(chunk_text)
                        chunks.append({"text": chunk_text, "metadata": chunk_meta})
                    current_chunk_sentences = [next_sentence]
                    current_chunk_len = len(next_sentence)
                else:
                    current_chunk_sentences.append(next_sentence)
                    current_chunk_len += len(next_sentence) + 1  # Add space length
                    
            # Flush final chunk
            if current_chunk_sentences:
                chunk_text = " ".join(current_chunk_sentences).strip()
                if chunk_text:
                    chunk_meta = metadata.copy()
                    chunk_meta["chunk_length"] = len(chunk_text)
                    chunks.append({"text": chunk_text, "metadata": chunk_meta})
                    
            for idx, ch in enumerate(chunks):
                ch["metadata"]["chunk_index"] = idx
                
            return chunks
            
        except Exception as e:
            # If semantic embedding fails, fall back to basic sentence grouping
            return self._fallback_chunk(sentences, metadata)

    def _fallback_chunk(self, sentences: List[str], metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = []
        current_chunk = []
        current_len = 0
        
        for s in sentences:
            if current_len + len(s) > self.max_chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk).strip()
                if chunk_text:
                    chunk_meta = metadata.copy()
                    chunk_meta["chunk_length"] = len(chunk_text)
                    chunks.append({"text": chunk_text, "metadata": chunk_meta})
                current_chunk = [s]
                current_len = len(s)
            else:
                current_chunk.append(s)
                current_len += len(s) + 1
                
        if current_chunk:
            chunk_text = " ".join(current_chunk).strip()
            if chunk_text:
                chunk_meta = metadata.copy()
                chunk_meta["chunk_length"] = len(chunk_text)
                chunks.append({"text": chunk_text, "metadata": chunk_meta})
                
        for idx, ch in enumerate(chunks):
            ch["metadata"]["chunk_index"] = idx
            
        return chunks
