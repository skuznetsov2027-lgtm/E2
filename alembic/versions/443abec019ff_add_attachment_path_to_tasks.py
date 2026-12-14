"""add attachment_path to tasks

Revision ID: 443abec019ff
Revises: 2e3d0fea2da3
Create Date: 2026-12-14 15:29:57.940504

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '443abec019ff'
down_revision: str | Sequence[str] | None = '2e3d0fea2da3'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("tasks", sa.Column("attachment_path", sa.String(length=500), nullable=True))  

def downgrade() -> None:
    op.drop_column("tasks", "attachment_path")
