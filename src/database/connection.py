import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from config.settings import settings
from src.database.models import Base

logger = logging.getLogger(__name__)

# Construct connection strings
postgres_url = f"postgresql://{settings.DB_USERNAME}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_DATABASE}"
sqlite_url = f"sqlite:///{settings.DB_SQLITE_PATH}"

engine = None
SessionLocal = None
using_sqlite = False

def initialize_engine():
    global engine, SessionLocal, using_sqlite
    
    if settings.DB_CONNECTION.lower() == "postgresql":
        try:
            logger.info("Attempting to connect to PostgreSQL...")
            engine = create_engine(postgres_url, connect_args={"connect_timeout": 5})
            # Test connection
            conn = engine.connect()
            conn.close()
            logger.info("PostgreSQL connection successful.")
            using_sqlite = False
        except Exception as e:
            logger.warning(f"PostgreSQL connection failed: {e}. Falling back to SQLite.")
            engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
            using_sqlite = True
    else:
        logger.info("SQLite database configured by default.")
        engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
        using_sqlite = True

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Initialize engine on import/module startup
initialize_engine()

# Scoped session for easy retrieval in non-web scripts
db_session = scoped_session(SessionLocal)

def get_db():
    """FastAPI dependency to retrieve db session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables in the database."""
    logger.info("Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database schema initialized successfully.")
