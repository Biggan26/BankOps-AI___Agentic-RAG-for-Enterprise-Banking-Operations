import pytest
from src.ingestion.pipeline import IngestionPipeline

def test_ingestion_pipeline_runs_successfully():
    pipeline = IngestionPipeline()
    # Ingest into a test collection name
    test_collection = "test_ingest_collection"
    
    # Run ingestion (this loads from data/documents/)
    indexed_count = pipeline.run(test_collection)
    
    # Assert
    assert indexed_count > 0
    # Clean up test collection
    pipeline.vector_store.delete_collection(test_collection)
