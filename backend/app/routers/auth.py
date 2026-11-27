"""Local account registration and login routes for FitMate AI."""

import hashlib
import hmac
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import UserAccount, UserProfile
from ..schemas import AuthResponse, LoginRequest, ProfileResponse, SignUpRequest

router = APIRouter(prefix="/api/auth", tags=["authentication"])


def hash_password(password: str, salt: str | None = None) -> str:
    """Create a PBKDF2 password hash suitable for this local project."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 310_000)
    return f"pbkdf2_sha256$310000${salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Compare a supplied password to the stored PBKDF2 value."""
    try:
        scheme, rounds, salt, expected = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), int(rounds)
        ).hex()
        return hmac.compare_digest(candidate, expected)
    except (ValueError, TypeError):
        return False


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignUpRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Create an account and its linked fitness profile."""
    if db.scalar(select(UserAccount).where(UserAccount.email == payload.email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    profile = UserProfile(
        display_name=payload.display_name,
        fitness_goal=payload.fitness_goal,
        experience_level=payload.experience_level,
        dietary_preference=payload.dietary_preference,
        user_type=payload.user_type,
    )
    db.add(profile)
    db.flush()
    account = UserAccount(
        user_id=profile.user_id,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(account)
    db.commit()
    db.refresh(profile)
    return AuthResponse(profile=ProfileResponse.model_validate(profile), email=account.email)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Validate a database-backed account and return its profile."""
    account = db.scalar(select(UserAccount).where(UserAccount.email == payload.email))
    if not account or not verify_password(payload.password, account.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return AuthResponse(profile=ProfileResponse.model_validate(account.profile), email=account.email)
