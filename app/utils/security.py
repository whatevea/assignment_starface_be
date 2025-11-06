import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt

from app.utils.config import settings


def get_password_hash(password):
    salt = os.urandom(16).hex()
    digest = hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(plain_password, hashed_password):
    try:
        salt, expected = hashed_password.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.sha256(f"{salt}:{plain_password}".encode("utf-8")).hexdigest()
    return hmac.compare_digest(candidate, expected)


def create_access_token(subject, expires_delta=None, extra_claims=None):
    claims = {"sub": subject}
    if extra_claims:
        claims.update(extra_claims)

    expires = expires_delta or timedelta(minutes=settings.jwt_expire_minutes)
    claims["exp"] = datetime.now(timezone.utc) + expires
    return jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token):
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
