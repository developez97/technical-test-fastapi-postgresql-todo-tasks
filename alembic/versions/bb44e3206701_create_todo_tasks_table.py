"""create todo tasks table

Revision ID: bb44e3206701
Revises: cdafe3e52bd8
Create Date: 2025-09-05 17:13:47.370353

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from datetime import datetime
from src.todo_tasks.models import State


# revision identifiers, used by Alembic.
revision: str = 'bb44e3206701'
down_revision: Union[str, Sequence[str], None] = 'cdafe3e52bd8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'todo_tasks',
        sa.Column('id', sa.Uuid, primary_key=True),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('state', postgresql.ENUM(State, name='state', create_type=False), default=State.PENDING),
        sa.Column('user_id', sa.Uuid, sa.ForeignKey("users.id", ondelete='CASCADE'), nullable=False),
        sa.Column('created_date', sa.DateTime(), default=datetime.now),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('todo_tasks', if_exists=True)
