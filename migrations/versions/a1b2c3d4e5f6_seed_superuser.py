"""Seed initial superuser

Revision ID: a1b2c3d4e5f6
Revises: e500eb7e7071
Create Date: 2025-11-04 17:50:00.000000
"""

from alembic import op
import sqlalchemy as sa

from app.utils.config import settings
from app.utils.security import get_password_hash

# revision identifiers, used by Alembic.
revision = "a1b2c3d4e5f6"
down_revision = "b7fd3c9a0b1c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    password_hash = get_password_hash(settings.superuser_password)
    op.execute(
        sa.text(
            """
            INSERT INTO users (email, full_name, hashed_password, role, is_active)
            VALUES (:email, :full_name, :hashed_password, 'admin', TRUE)
            ON CONFLICT (email) DO NOTHING
            """
        ).bindparams(
            email=settings.superuser_email,
            full_name=settings.superuser_name,
            hashed_password=password_hash,
        )
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            """
            DELETE FROM users
            WHERE email = :email
            """
        ).bindparams(email=settings.superuser_email)
    )
