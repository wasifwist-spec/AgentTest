"""
Educator model - represents authenticated users.
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.config.database import Base
import uuid


class Educator(Base):
    """Educator/User model."""

    __tablename__ = "educators"

    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    # Profile
    full_name = Column(String(255), nullable=False)
    institution = Column(String(255), nullable=True)

    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)

    # Storage tracking (in bytes)
    storage_used = Column(BigInteger, default=0, nullable=False)
    storage_quota = Column(BigInteger, default=524288000, nullable=False)  # 500MB default

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    content = relationship("Content", back_populates="educator", cascade="all, delete-orphan")
    sessions = relationship("Session", back_populates="educator", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Educator {self.email}>"

    @property
    def storage_percentage(self) -> float:
        """Calculate storage usage percentage."""
        if self.storage_quota == 0:
            return 0.0
        return (self.storage_used / self.storage_quota) * 100

    @property
    def is_storage_warning(self) -> bool:
        """Check if storage is above warning threshold (80%)."""
        return self.storage_percentage >= 80.0

    @property
    def is_storage_full(self) -> bool:
        """Check if storage quota is exceeded."""
        return self.storage_used >= self.storage_quota
