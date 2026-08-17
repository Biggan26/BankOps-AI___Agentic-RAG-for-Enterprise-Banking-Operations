from config.settings import settings

def get_collection_name() -> str:
    """Retrieve the primary active vector search collection name."""
    return settings.QDRANT_COLLECTION
