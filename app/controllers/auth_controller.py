from datetime import timedelta

from fastapi import HTTPException, status

from app.models import User, UserRole
from app.utils.config import settings
from app.utils.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from app.utils.serializers import serialize_user


def _ensure_fields(data, fields):
    for key in fields:
        if not data.get(key):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing field: {key}",
            )


def register_user(db, payload):
    _ensure_fields(payload, ["email", "full_name", "password"])

    existing = db.query(User).filter(User.email == payload["email"]).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account with this email already exists.",
        )

    hashed_password = get_password_hash(payload["password"])
    user = User(
        email=payload["email"],
        full_name=payload["full_name"],
        hashed_password=hashed_password,
        role=UserRole.CLIENT.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db, payload):
    _ensure_fields(payload, ["email", "password"])

    user = db.query(User).filter(User.email == payload["email"]).first()
    if not user or not verify_password(payload["password"], user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    token = create_access_token(
        subject=user.email,
        expires_delta=timedelta(minutes=settings.jwt_expire_minutes),
        extra_claims={"role": user.role.value},
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": serialize_user(user),
    }
    
