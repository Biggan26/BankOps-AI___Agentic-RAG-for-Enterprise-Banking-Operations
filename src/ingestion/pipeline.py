import logging
from typing import Optional
from src.ingestion.loaders import DocumentLoader
from src.ingestion.parsers import DocumentParser
from src.ingestion.cleaners import DocumentCleaner
from src.ingestion.metadata import MetadataExtractor
from src.chunking.recursive import RecursiveCharacterChunker
from src.embeddings.provider import get_embedding_provider
from src.vectorstore.qdrant import QdrantVectorStore

logger = logging.getLogger(__name__)

class IngestionPipeline:
    """Manages the end-to-end flow from documents to vector store."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.loader = DocumentLoader()
        self.parser = DocumentParser()
        self.cleaner = DocumentCleaner()
        self.metadata_extractor = MetadataExtractor()
        self.chunker = RecursiveCharacterChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        
        self.embedding_provider = get_embedding_provider()
        self.vector_store = QdrantVectorStore()

    def run(self, collection_name: str) -> int:
        """
        Execute ingestion.
        
        Returns:
            Number of chunks successfully indexed.
        """
        logger.info("Starting ingestion pipeline run...")
        
        # 1. Initialize Vector Collection
        dimension = self.embedding_provider.get_dimension()
        self.vector_store.create_collection(collection_name, dimension)

        # 2. Discover & Load documents
        raw_docs = self.loader.load()
        if not raw_docs:
            logger.warning("No documents discovered to index.")
            return 0
            
        all_chunks = []
        
        # 3. Process each document
        for raw_doc in raw_docs:
            try:
                parsed_doc = self.parser.parse(raw_doc)
                cleaned_doc = self.cleaner.clean(parsed_doc)
                doc_with_meta = self.metadata_extractor.extract(cleaned_doc)
                
                # Chunk document
                doc_chunks = self.chunker.chunk(
                    doc_with_meta["raw_text"],
                    doc_with_meta["metadata"]
                )
                all_chunks.extend(doc_chunks)
                logger.info(f"Chunked '{doc_with_meta['metadata']['title']}' into {len(doc_chunks)} chunks.")
            except Exception as e:
                logger.error(f"Error processing document {raw_doc.get('filename')}: {e}")
                
        if not all_chunks:
            logger.warning("No chunks generated from documents.")
            return 0
            
        logger.info(f"Generated a total of {len(all_chunks)} chunks. Generating embeddings...")
        
        # 4. Generate embeddings
        chunk_texts = [ch["text"] for ch in all_chunks]
        try:
            embeddings = self.embedding_provider.embed_documents(chunk_texts)
            
            # 5. Save in Vector Database
            self.vector_store.upsert_chunks(
                collection_name=collection_name,
                chunks=all_chunks,
                embeddings=embeddings
            )
            logger.info(f"Successfully indexed {len(all_chunks)} chunks into vector store.")
            return len(all_chunks)
        except Exception as e:
            logger.error(f"Error generating embeddings or saving in vector store: {e}")
            raise e
