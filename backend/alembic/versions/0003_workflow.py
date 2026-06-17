"""workflow: scan assignment + scan notes

Revision ID: 0003_workflow
Revises: 0002_auth
Create Date: 2026-06-16
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.core.types import GUID

revision: str = "0003_workflow"
down_revision: Union[str, None] = "0002_auth"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # SQLite supports ADD COLUMN natively; skip the inline FK (unnamed FKs can't
    # be added via batch on SQLite, and SQLite doesn't enforce FKs by default).
    op.add_column("scans", sa.Column("assigned_to", GUID(), nullable=True))
    op.create_index("ix_scans_assigned_to", "scans", ["assigned_to"])

    op.create_table(
        "scan_notes",
        sa.Column("id", GUID(), primary_key=True),
        sa.Column("scan_id", GUID(), sa.ForeignKey("scans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("author_id", GUID(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_scan_notes_scan_id", "scan_notes", ["scan_id"])
    op.create_index("ix_scan_notes_created_at", "scan_notes", ["created_at"])


def downgrade() -> None:
    op.drop_table("scan_notes")
    op.drop_index("ix_scans_assigned_to", table_name="scans")
    with op.batch_alter_table("scans") as batch:
        batch.drop_column("assigned_to")
