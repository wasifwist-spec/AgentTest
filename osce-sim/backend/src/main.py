"""
EdAI Educator Portal - FastAPI Application
Main entry point for the backend API.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.config.settings import settings
from src.config.database import init_db, close_db
import logging

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - startup and shutdown events."""
    # Startup
    logger.info("Starting EdAI Educator Portal API...")
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

    yield

    # Shutdown
    logger.info("Shutting down EdAI Educator Portal API...")
    await close_db()
    logger.info("Database connections closed")


# Create FastAPI application
app = FastAPI(
    title="EdAI Educator Portal API",
    description="AI-powered educational content generation platform for medical educators",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from src.api.auth import router as auth_router
from src.api.worksheet import router as worksheet_router
from src.api.lesson_plan import router as lesson_plan_router
from src.api.writing_feedback import router as writing_feedback_router
from src.api.presentation import router as presentation_router
from src.api.rubric import router as rubric_router
from src.api.text_rewriter import router as text_rewriter_router
from src.api.report_card_comment import router as report_card_comment_router

app.include_router(auth_router)
app.include_router(worksheet_router)
app.include_router(lesson_plan_router)
app.include_router(writing_feedback_router)
app.include_router(presentation_router)
app.include_router(rubric_router)
app.include_router(text_rewriter_router)
app.include_router(report_card_comment_router)


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "EdAI Educator Portal API",
        "version": "1.0.0",
        "status": "running",
        "environment": settings.ENVIRONMENT
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG
    }


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred processing your request",
            "code": "INTERNAL_ERROR"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
