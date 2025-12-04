"""
Session model - tracks authenticated user sessions.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.config.database import Base
import uuid


class Session(Base):
    """User session model for JWT token tracking."""

    __tablename__ = "sessions"

    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Foreign keys
    educator_id = Column(String(36), ForeignKey("educators.id", ondelete="CASCADE"), nullable=False, index=True)

    # Token data
    access_token = Column(Text, nullable=False, unique=True)
    refresh_token = Column(Text, nullable=True, unique=True)

    # Session metadata
    is_active = Column(Boolean, default=True, nullable=False)
    ip_address = Column(String(45), nullable=True)  # IPv6 max length
    user_agent = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    last_activity = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    educator = relationship("Educator", back_populates="sessions")

    def __repr__(self):
        return f"<Session {self.id} for {self.educator_id}>"

    @property
    def is_expired(self) -> bool:
        """Check if session is expired."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc) > self.expires_at
