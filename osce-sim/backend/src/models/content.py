"""
Content model - stores generated educational content.
"""
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Index, Enum, JSON
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.config.database import Base
from src.config.settings import settings
import uuid
import enum


class ContentType(str, enum.Enum):
    """Content type enumeration."""
    WORKSHEET = "worksheet"
    LESSON_PLAN = "lesson_plan"
    WRITING_FEEDBACK = "writing_feedback"
    PRESENTATION = "presentation"
    RUBRIC = "rubric"
    TEXT_REWRITER = "text_rewriter"
    REPORT_CARD_COMMENT = "report_card_comment"


class ContentStatus(str, enum.Enum):
    """Content generation status."""
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class Content(Base):
    """Generated content model."""

    __tablename__ = "content"

    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Foreign keys
    educator_id = Column(String(36), ForeignKey("educators.id", ondelete="CASCADE"), nullable=False, index=True)

    # Content metadata
    title = Column(String(500), nullable=False)
    content_type = Column(Enum(ContentType), nullable=False, index=True)
    status = Column(Enum(ContentStatus), default=ContentStatus.PENDING, nullable=False)

    # Input data (what the educator provided)
    # Use JSON for SQLite compatibility, JSONB for PostgreSQL performance
    input_data = Column(JSON if settings.DATABASE_URL.startswith("sqlite") else JSONB, nullable=False)

    # Generated output (structured JSON based on module type)
    output_data = Column(JSON if settings.DATABASE_URL.startswith("sqlite") else JSONB, nullable=True)

    # AI generation metadata
    ai_provider = Column(String(50), nullable=True)  # "openai" or "anthropic"
    ai_model = Column(String(100), nullable=True)  # e.g., "gpt-4o"
    generation_time_ms = Column(Integer, nullable=True)  # Time taken to generate

    # Error tracking
    error_message = Column(Text, nullable=True)

    # Version tracking (for FR-011: keep 5 versions)
    version = Column(Integer, default=1, nullable=False)
    parent_id = Column(String(36), ForeignKey("content.id", ondelete="SET NULL"), nullable=True)

    # File storage
    file_size_bytes = Column(Integer, default=0, nullable=False)

    # Search optimization (full-text search) - PostgreSQL only
    # SQLite doesn't support TSVECTOR, so we'll skip it for now
    search_vector = Column(TSVECTOR, nullable=True) if not settings.DATABASE_URL.startswith("sqlite") else None

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    educator = relationship("Educator", back_populates="content")
    versions = relationship("Content", backref="parent", remote_side=[id])

    # Define indexes - skip PostgreSQL-specific ones for SQLite
    if settings.DATABASE_URL.startswith("sqlite"):
        __table_args__ = (
            # Index for filtering by educator and type
            Index("idx_content_educator_type", "educator_id", "content_type"),
        )
    else:
        __table_args__ = (
            # Index for full-text search (PostgreSQL only)
            Index("idx_content_search", "search_vector", postgresql_using="gin"),
            # Index for filtering by educator and type
            Index("idx_content_educator_type", "educator_id", "content_type"),
        )

    def __repr__(self):
        return f"<Content {self.title} ({self.content_type})>"
