"""Align user schema with application model

Revision ID: b7fd3c9a0b1c
Revises: e500eb7e7071
Create Date: 2025-11-04 18:35:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

from app.utils.security import get_password_hash

# revision identifiers, used by Alembic.
revision = "b7fd3c9a0b1c"
down_revision = "e500eb7e7071"
branch_labels = None
depends_on = None

role_enum = sa.Enum("admin", "client", name="userrole")


def _column_exists(inspector, table_name: str, column_name: str) -> bool:
    return any(col["name"] == column_name for col in inspector.get_columns(table_name))


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if _column_exists(inspector, "users", "name") and not _column_exists(inspector, "users", "full_name"):
        op.alter_column("users", "name", new_column_name="full_name")

    if not _column_exists(inspector, "users", "hashed_password"):
        op.add_column(
            "users",
            sa.Column("hashed_password", sa.String(length=512), nullable=True),
        )
        default_hash = get_password_hash("changeme123!")
        op.execute(
            sa.text(
                "UPDATE users SET hashed_password = :hash WHERE hashed_password IS NULL"
            ).bindparams(hash=default_hash)
        )
        op.alter_column("users", "hashed_password", nullable=False)

    if not _column_exists(inspector, "users", "role"):
        role_enum.create(bind=bind, checkfirst=True)
        op.add_column(
            "users",
            sa.Column(
                "role",
                role_enum,
                nullable=False,
                server_default="client",
            ),
        )

    if not _column_exists(inspector, "users", "is_active"):
        op.add_column(
            "users",
            sa.Column(
                "is_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.sql.expression.true(),
            ),
        )

    if not _column_exists(inspector, "users", "created_at"):
        op.add_column(
            "users",
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
        )

    if not _column_exists(inspector, "users", "updated_at"):
        op.add_column(
            "users",
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if _column_exists(inspector, "users", "updated_at"):
        op.drop_column("users", "updated_at")

    if _column_exists(inspector, "users", "created_at"):
        op.drop_column("users", "created_at")

    if _column_exists(inspector, "users", "is_active"):
        op.drop_column("users", "is_active")

    if _column_exists(inspector, "users", "role"):
        op.drop_column("users", "role")
        role_enum.drop(bind=bind, checkfirst=True)

    if _column_exists(inspector, "users", "hashed_password"):
        op.drop_column("users", "hashed_password")

    if _column_exists(inspector, "users", "full_name") and not _column_exists(
        inspector, "users", "name"
    ):
        op.alter_column("users", "full_name", new_column_name="name")
