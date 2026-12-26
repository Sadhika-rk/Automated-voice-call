"""
routes/auth.py
--------------
Admin login and authentication.
"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db, settings
from app.models.admin import AdminUser, Role
from app.schemas.dashboard import LoginRequest, LoginResponse

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


@router.post("/login", response_model=LoginResponse, summary="Admin login")
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate an admin user and return a JWT access token.
    """
    # Find user by email
    result = await db.execute(
        select(AdminUser)
        .where(AdminUser.email == payload.email)
        .where(AdminUser.is_active == True)
    )
    user = result.scalar_one_or_none()

    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Get role name
    role_result = await db.execute(
        select(Role).where(Role.id == user.role_id)
    )
    role = role_result.scalar_one_or_none()
    role_name = role.role_name if role else "unknown"

    # Update last_login
    user.last_login = datetime.utcnow()

    # Create token
    token = create_access_token({
        "sub":   str(user.id),
        "email": user.email,
        "role":  role_name,
    })

    return LoginResponse(
        access_token = token,
        token_type   = "bearer",
        user_name    = user.full_name,
        role         = role_name,
        expires_in   = settings.JWT_EXPIRE_MINUTES,
    )


@router.get("/me", summary="Get current logged-in user info")
async def get_me(db: AsyncSession = Depends(get_db)):
    """Placeholder — in production, decode JWT token and return user info."""
    return {"message": "Implement JWT decode middleware to protect this endpoint"}
