"""usage_and_incidents

Revision ID: 8c9d0e1f2a3b
Revises: 6a7b8c9d0e1f
Create Date: 2026-07-05 20:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '8c9d0e1f2a3b'
down_revision: Union[str, Sequence[str], None] = '6a7b8c9d0e1f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'usage_events',
        sa.Column('idempotency_key', sa.Text(), nullable=False),
        sa.Column('run_id', sa.Text(), nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('tokens_in_delta', sa.Integer(), server_default='0', nullable=False),
        sa.Column('tokens_out_delta', sa.Integer(), server_default='0', nullable=False),
        sa.Column('estimated_cost_delta', sa.Numeric(12, 6), server_default='0', nullable=False),
        sa.Column('storage_delta_mb', sa.Numeric(12, 6), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('idempotency_key'),
    )
    op.create_index('ix_usage_events_run_id', 'usage_events', ['run_id'], unique=False)
    op.create_index('ix_usage_events_org_id', 'usage_events', ['org_id'], unique=False)
    op.create_index('ix_usage_events_agent_id', 'usage_events', ['agent_id'], unique=False)

    op.create_table(
        'incidents',
        sa.Column('id', sa.Text(), nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('run_id', sa.Text(), nullable=True),
        sa.Column('agent_id', sa.Text(), nullable=True),
        sa.Column('channel_kind', sa.String(length=64), nullable=True),
        sa.Column('tool_key', sa.Text(), nullable=True),
        sa.Column('incident_type', sa.String(length=64), nullable=False),
        sa.Column('severity', sa.String(length=32), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('provider', sa.Text(), nullable=True),
        sa.Column('occurred_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_incidents_org_id', 'incidents', ['org_id'], unique=False)
    op.create_index('ix_incidents_run_id', 'incidents', ['run_id'], unique=False)
    op.create_index('ix_incidents_agent_id', 'incidents', ['agent_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_incidents_agent_id', table_name='incidents')
    op.drop_index('ix_incidents_run_id', table_name='incidents')
    op.drop_index('ix_incidents_org_id', table_name='incidents')
    op.drop_table('incidents')
    op.drop_index('ix_usage_events_agent_id', table_name='usage_events')
    op.drop_index('ix_usage_events_org_id', table_name='usage_events')
    op.drop_index('ix_usage_events_run_id', table_name='usage_events')
    op.drop_table('usage_events')
