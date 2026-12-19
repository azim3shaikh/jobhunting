"""Authentication API routes."""

from app.api.deps import get_current_candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_token_pair,
    decode_token,
    create_access_token,
)
from app.models.candidate import Candidate
from app.schemas.auth import (
    Token,
    TokenPair,
    UserRegister,
    UserLogin,
    RefreshTokenRequest,
    AuthResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user and create candidate profile."""
    # Check if user already exists
    result = await db.execute(
        select(Candidate).where(Candidate.email == user_data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create candidate profile (user_id would come from Supabase Auth in production)
    # For now, we'll use a placeholder - in real implementation, this would be linked to Supabase auth
    from uuid import uuid4
    user_id = uuid4()

    candidate = Candidate(
        user_id=user_id,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
    )
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)

    # Create tokens
    tokens = create_token_pair(candidate.user_id, candidate.email)

    return AuthResponse(
        user=UserResponse(
            id=candidate.id,
            email=candidate.email,
            full_name=candidate.full_name,
            created_at=candidate.created_at.isoformat(),
        ),
        tokens=TokenPair(**tokens),
    )


@router.post("/login", response_model=TokenPair)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """Login with email and password."""
    result = await db.execute(
        select(Candidate).where(Candidate.email == credentials.email)
    )
    candidate = result.scalar_one_or_none()

    if not candidate or not candidate.hashed_password or not verify_password(
        credentials.password, candidate.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    tokens = create_token_pair(candidate.user_id, candidate.email)
    return TokenPair(**tokens)


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(
    request: RefreshTokenRequest,
):
    """Refresh access token using refresh token."""
    token_data = decode_token(request.refresh_token)
    if not token_data or token_data.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    # Create new token pair
    tokens = create_token_pair(token_data.sub, token_data.email)
    return TokenPair(**tokens)


@router.post("/logout")
async def logout():
    """Logout (client-side token removal)."""
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    candidate: Candidate = Depends(get_current_candidate),
):
    """Get current user information."""
    return UserResponse(
        id=candidate.id,
        email=candidate.email,
        full_name=candidate.full_name,
        created_at=candidate.created_at.isoformat(),
    )