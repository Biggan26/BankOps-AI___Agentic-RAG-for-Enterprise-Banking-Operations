import logging
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from src.vectorstore.base import BaseVectorStore
from config.settings import settings

logger = logging.getLogger(__name__)

class QdrantVectorStore(BaseVectorStore):
    """Qdrant client wrapper for semantic document search."""
    
    def __init__(self):
        self.in_memory = settings.QDRANT_IN_MEMORY
        self.host = settings.QDRANT_HOST
        self.port = settings.QDRANT_PORT
        self.collection_name = settings.QDRANT_COLLECTION
        
        self._client = None
        self.connect()

    def connect(self):
        """Establish client connection."""
        try:
            if self.in_memory:
                logger.info("Initializing local file-backed Qdrant client...")
                self._client = QdrantClient(path="qdrant_storage")
            else:
                logger.info(f"Connecting to Qdrant server at {self.host}:{self.port}...")
                self._client = QdrantClient(host=self.host, port=self.port, timeout=5)
                # Test connection
                self._client.get_collections()
                logger.info("Successfully connected to Qdrant server.")
        except Exception as e:
            logger.warning(f"Failed to connect to Qdrant server: {e}. Falling back to local file-backed Qdrant.")
            self._client = QdrantClient(path="qdrant_storage")
            self.in_memory = True

    @property
    def client(self) -> QdrantClient:
        if self._client is None:
            self.connect()
        return self._client

    def create_collection(self, collection_name: str, vector_size: int) -> None:
        try:
            # Check if exists
            exists = self.client.collection_exists(collection_name=collection_name)
            if not exists:
                logger.info(f"Creating Qdrant collection: '{collection_name}' (dim={vector_size})")
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
                )
            else:
                logger.info(f"Qdrant collection '{collection_name}' already exists.")
        except Exception as e:
            logger.error(f"Error creating collection {collection_name}: {e}")
            raise e

    def upsert_chunks(self, collection_name: str, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks count must match embeddings count.")
            
        points = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            # Unique integer or UUID. We'll use a simple index hash or auto-incrementing ID.
            # A combination of source filename and chunk index works great as an ID or we can generate a UUID.
            import uuid
            # Deterministic UUID based on content to avoid duplicates on multiple runs
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{chunk['metadata'].get('source_path', '')}_ch_{chunk['metadata'].get('chunk_index', idx)}"))
            
            # Combine text and metadata flat into payload
            payload = {
                "text": chunk["text"],
                **chunk["metadata"]
            }
            
            points.append(PointStruct(
                id=point_id,
                vector=embedding,
                payload=payload
            ))
            
        try:
            logger.info(f"Upserting {len(points)} points into Qdrant collection '{collection_name}'...")
            self.client.upsert(
                collection_name=collection_name,
                points=points
            )
            logger.info("Upsert completed successfully.")
        except Exception as e:
            logger.error(f"Error upserting points: {e}")
            raise e

    def search(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        # Convert dictionary filters into Qdrant filter
        qdrant_filter = None
        if filter_dict:
            conditions = []
            for key, val in filter_dict.items():
                conditions.append(FieldCondition(
                    key=key,
                    match=MatchValue(value=val)
                ))
            if conditions:
                qdrant_filter = Filter(must=conditions)
                
        try:
            response = self.client.query_points(
                collection_name=collection_name,
                query=query_vector,
                query_filter=qdrant_filter,
                limit=limit
            )
            
            results = []
            for hit in response.points:
                payload = hit.payload.copy() if hit.payload else {}
                text = payload.pop("text", "")
                results.append({
                    "text": text,
                    "score": hit.score,
                    "metadata": payload  # Remaining fields in payload are metadata
                })
            return results
        except Exception as e:
            logger.error(f"Error executing vector search in {collection_name}: {e}")
            return []

    def delete_collection(self, collection_name: str) -> None:
        try:
            if self.client.collection_exists(collection_name=collection_name):
                self.client.delete_collection(collection_name=collection_name)
                logger.info(f"Deleted collection '{collection_name}'.")
        except Exception as e:
            logger.error(f"Error deleting collection {collection_name}: {e}")
            raise e
