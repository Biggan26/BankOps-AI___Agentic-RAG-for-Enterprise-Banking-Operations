from sqlalchemy.orm import Session
from fastapi import Depends
from src.database.connection import get_db

# Expose get_db dependency directly for API route injection
def get_db_session() -> Session:
    """FastAPI Dependency for database session retrieval."""
    db_gen = get_db()
    db = next(db_gen)
    try:
        return db
    finally:
        pass
