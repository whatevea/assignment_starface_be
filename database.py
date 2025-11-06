"""
Backwards-compatible re-export for legacy imports.

Prefer importing from `app.infra.db`.
"""

from app.models import Base  # noqa: F401
from app.infra.db import SessionLocal, engine, get_db  # noqa: F401
