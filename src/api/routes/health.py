from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.database.connection import get_db

router = APIRouter()

@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint to monitor API status and database connectivity."""
    db_ok = False
    db_connection_type = "unknown"
    
    try:
        # Run a simple query to verify db connectivity
        db.execute(type("DummyQuery", (), {"compile": lambda self: "SELECT 1"})())
        db_ok = True
        
        # Check engine URL string to determine driver in use
        from src.database.connection import using_sqlite
        db_connection_type = "SQLite" if using_sqlite else "PostgreSQL"
    except Exception as e:
        # Connection failed
        pass
        
    return {
        "status": "healthy",
        "database": {
            "connected": db_ok,
            "engine": db_connection_type
        }
    }
