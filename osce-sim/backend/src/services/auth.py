"""
Authentication service - handles user authentication logic.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models.educator import Educator
from src.models.session import Session
from src.config.settings import settings
import uuid


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Authentication service for user management and JWT tokens."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Create a JWT refresh token (7 days expiration)."""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=7)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> dict:
        """Decode and verify a JWT token."""
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            return payload
        except JWTError:
            raise ValueError("Invalid token")

    @staticmethod
    async def register_educator(
        db: AsyncSession,
        email: str,
        password: str,
        full_name: str,
        institution: Optional[str] = None
    ) -> Educator:
        """Register a new educator."""
        # Check if email already exists
        result = await db.execute(select(Educator).where(Educator.email == email))
        existing_educator = result.scalar_one_or_none()
        if existing_educator:
            raise ValueError("Email already registered")

        # Create new educator
        hashed_password = AuthService.hash_password(password)
        educator = Educator(
            email=email,
            password_hash=hashed_password,
            full_name=full_name,
            institution=institution,
        )
        db.add(educator)
        await db.commit()
        await db.refresh(educator)
        return educator

    @staticmethod
    async def authenticate_educator(
        db: AsyncSession,
        email: str,
        password: str
    ) -> Optional[Educator]:
        """Authenticate an educator by email and password."""
        result = await db.execute(select(Educator).where(Educator.email == email))
        educator = result.scalar_one_or_none()

        if not educator:
            return None

        if not AuthService.verify_password(password, educator.password_hash):
            return None

        if not educator.is_active:
            raise ValueError("Account is disabled")

        # Update last login
        educator.last_login = datetime.now(timezone.utc)
        await db.commit()

        return educator

    @staticmethod
    async def create_session(
        db: AsyncSession,
        educator_id: str,
        access_token: str,
        refresh_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Session:
        """Create a new session for an educator."""
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        session = Session(
            educator_id=educator_id,
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    @staticmethod
    async def get_educator_by_token(db: AsyncSession, token: str) -> Optional[Educator]:
        """Get educator from access token."""
        try:
            payload = AuthService.decode_token(token)
            educator_id: str = payload.get("sub")
            if educator_id is None:
                return None

            result = await db.execute(select(Educator).where(Educator.id == educator_id))
            educator = result.scalar_one_or_none()
            return educator
        except ValueError:
            return None

    @staticmethod
    async def invalidate_session(db: AsyncSession, access_token: str) -> bool:
        """Invalidate a session (logout)."""
        result = await db.execute(
            select(Session).where(Session.access_token == access_token)
        )
        session = result.scalar_one_or_none()

        if session:
            session.is_active = False
            await db.commit()
            return True
        return False

    @staticmethod
    async def change_password(
        db: AsyncSession,
        educator: Educator,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change educator password."""
        if not AuthService.verify_password(current_password, educator.password_hash):
            raise ValueError("Current password is incorrect")

        educator.password_hash = AuthService.hash_password(new_password)
        await db.commit()
        return True
