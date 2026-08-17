import os
import sys
import logging
from config.settings import settings

# Ensure logging is configured
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def run_ingestion():
    """Execute the pipeline ingestion process."""
    try:
        from src.ingestion.pipeline import IngestionPipeline
        
        logger.info("Initializing Ingestion Pipeline...")
        pipeline = IngestionPipeline()
        
        collection_name = settings.QDRANT_COLLECTION
        logger.info(f"Target Qdrant collection: {collection_name}")
        
        indexed_count = pipeline.run(collection_name)
        logger.info(f"Ingestion completed. Total indexed chunks: {indexed_count}")
        
    except Exception as e:
        logger.error(f"Critical error running ingestion pipeline: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_ingestion()
