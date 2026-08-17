import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings
from src.api.routes import chat, cases, customers, transactions, health

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise RAG & Agentic AI Copilot for Banking Operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register endpoints
# We match the prefix paths requested in section 9 and 29
app.include_router(health.router, prefix="/api/v1", tags=["system"])
app.include_router(chat.router, prefix="/api/v1", tags=["agent"])
app.include_router(cases.router, prefix="/api/v1", tags=["cases"])
app.include_router(customers.router, prefix="/api/v1", tags=["customers"])
app.include_router(transactions.router, prefix="/api/v1", tags=["transactions"])

@app.get("/")
def read_root():
    return {
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "version": "1.0.0",
        "endpoints": {
            "swagger": "/docs",
            "health": "/api/v1/health"
        }
    }

logger.info(f"{settings.APP_NAME} FastAPI app initialized successfully.")
ZOOM_LEVEL_1_9 = 1.0  # reference tracker
