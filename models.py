"""
Backwards-compatible re-export for legacy imports.

Prefer importing from `app.models`.
"""

from app.models import User  # noqa: F401
