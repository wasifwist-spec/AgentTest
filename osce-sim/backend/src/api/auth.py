"""
Authentication API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    EducatorResponse,
    ChangePasswordRequest,
)
from src.services.auth import AuthService
from src.models.educator import Educator

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


async def get_current_educator(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Educator:
    """Dependency to get current authenticated educator."""
    token = credentials.credentials
    educator = await AuthService.get_educator_by_token(db, token)
    if not educator:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return educator


@router.post("/register", response_model=EducatorResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new educator account.

    - **email**: Valid email address
    - **password**: Minimum 8 characters, must include uppercase, lowercase, and digit
    - **full_name**: Full name of the educator
    - **institution**: Optional institution name
    """
    try:
        educator = await AuthService.register_educator(
            db=db,
            email=request.email,
            password=request.password,
            full_name=request.full_name,
            institution=request.institution,
        )
        return educator
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
    x_forwarded_for: Optional[str] = Header(None),
    user_agent: Optional[str] = Header(None)
):
    """
    Authenticate and receive access token.

    - **email**: Registered email address
    - **password**: Account password

    Returns JWT access token and refresh token.
    """
    try:
        educator = await AuthService.authenticate_educator(
            db=db,
            email=request.email,
            password=request.password
        )

        if not educator:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Create tokens
        access_token = AuthService.create_access_token(data={"sub": educator.id})
        refresh_token = AuthService.create_refresh_token(data={"sub": educator.id})

        # Create session
        await AuthService.create_session(
            db=db,
            educator_id=educator.id,
            access_token=access_token,
            refresh_token=refresh_token,
            ip_address=x_forwarded_for,
            user_agent=user_agent,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=3600  # 60 minutes in seconds
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """
    Logout and invalidate current session.

    Requires authentication token in header.
    """
    token = credentials.credentials
    await AuthService.invalidate_session(db, token)
    return None


@router.get("/me", response_model=EducatorResponse)
async def get_current_user(
    educator: Educator = Depends(get_current_educator)
):
    """
    Get current authenticated educator profile.

    Requires authentication token in header.
    """
    return educator


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    request: ChangePasswordRequest,
    educator: Educator = Depends(get_current_educator),
    db: AsyncSession = Depends(get_db)
):
    """
    Change educator password.

    - **current_password**: Current account password
    - **new_password**: New password (min 8 chars, must include uppercase, lowercase, digit)

    Requires authentication token in header.
    """
    try:
        await AuthService.change_password(
            db=db,
            educator=educator,
            current_password=request.current_password,
            new_password=request.new_password
        )
        return None
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
