"""budget_decisions

Revision ID: 6a7b8c9d0e1f
Revises: 2f6d3c1a9b8e
Create Date: 2026-07-05 19:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '6a7b8c9d0e1f'
down_revision: Union[str, Sequence[str], None] = '2f6d3c1a9b8e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'budget_decisions',
        sa.Column('id', sa.Text(), nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('agent_version_id', sa.Text(), nullable=False),
        sa.Column('channel_kind', sa.String(length=64), nullable=False),
        sa.Column('allowed', sa.Boolean(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('soft_limit_tokens', sa.Integer(), server_default='0', nullable=False),
        sa.Column('hard_limit_tokens', sa.Integer(), server_default='0', nullable=False),
        sa.Column('max_tool_calls', sa.Integer(), server_default='0', nullable=False),
        sa.Column('max_runtime_ms', sa.Integer(), server_default='0', nullable=False),
        sa.Column('warning_thresholds', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('policy_revision', sa.Text(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_budget_decisions_org_id', 'budget_decisions', ['org_id'], unique=False)
    op.create_index('ix_budget_decisions_agent_id', 'budget_decisions', ['agent_id'], unique=False)
    op.create_index('ix_budget_decisions_agent_version_id', 'budget_decisions', ['agent_version_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_budget_decisions_agent_version_id', table_name='budget_decisions')
    op.drop_index('ix_budget_decisions_agent_id', table_name='budget_decisions')
    op.drop_index('ix_budget_decisions_org_id', table_name='budget_decisions')
    op.drop_table('budget_decisions')
