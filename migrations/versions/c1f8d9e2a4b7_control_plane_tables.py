"""control_plane_tables

Revision ID: c1f8d9e2a4b7
Revises: a1b2c3d4e5f6
Create Date: 2026-07-05 18:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = 'c1f8d9e2a4b7'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'agent_versions',
        sa.Column('id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('version_number', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=32), server_default='draft', nullable=False),
        sa.Column('model', sa.Text(), nullable=False),
        sa.Column('instructions', sa.Text(), server_default='', nullable=False),
        sa.Column('skills', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('tools', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('channel_policy', postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('sandbox_policy', postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('budget_policy', postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('publish_allowed', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('publish_blocked_reasons', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('publish_warnings', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('policy_revision', sa.Text(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_agent_versions_agent_id', 'agent_versions', ['agent_id'], unique=False)

    op.create_table(
        'channel_bindings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('channel_kind', sa.String(length=64), nullable=False),
        sa.Column('external_chat_id', sa.Text(), nullable=False),
        sa.Column('external_user_id', sa.Text(), nullable=True),
        sa.Column('bot_id', sa.Text(), nullable=False),
        sa.Column('signing_secret', sa.Text(), nullable=False),
        sa.Column('pachca_org_id', sa.Text(), nullable=True),
        sa.Column('agent_version_id', sa.Text(), nullable=True),
        sa.Column('tool_bindings', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('enabled', sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['agent_version_id'], ['agent_versions.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_channel_bindings_agent_id', 'channel_bindings', ['agent_id'], unique=False)
    op.create_index('ix_channel_bindings_channel_kind', 'channel_bindings', ['channel_kind'], unique=False)
    op.create_index('ix_channel_bindings_external_chat_id', 'channel_bindings', ['external_chat_id'], unique=False)

    op.create_table(
        'run_ingests',
        sa.Column('run_id', sa.Text(), nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('agent_version_id', sa.Text(), nullable=False),
        sa.Column('instance_key', sa.Text(), nullable=False),
        sa.Column('channel_kind', sa.String(length=64), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('started_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('finished_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('first_token_latency_ms', sa.Integer(), nullable=True),
        sa.Column('total_latency_ms', sa.Integer(), nullable=True),
        sa.Column('tokens_in', sa.Integer(), nullable=True),
        sa.Column('tokens_out', sa.Integer(), nullable=True),
        sa.Column('estimated_cost', sa.Numeric(12, 6), nullable=True),
        sa.Column('trace_id', sa.Text(), nullable=False),
        sa.Column('budget_decision_id', sa.Text(), nullable=True),
        sa.Column('step_summaries', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('run_id'),
    )
    op.create_index('ix_run_ingests_org_id', 'run_ingests', ['org_id'], unique=False)
    op.create_index('ix_run_ingests_agent_id', 'run_ingests', ['agent_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_run_ingests_agent_id', table_name='run_ingests')
    op.drop_index('ix_run_ingests_org_id', table_name='run_ingests')
    op.drop_table('run_ingests')
    op.drop_index('ix_channel_bindings_external_chat_id', table_name='channel_bindings')
    op.drop_index('ix_channel_bindings_channel_kind', table_name='channel_bindings')
    op.drop_index('ix_channel_bindings_agent_id', table_name='channel_bindings')
    op.drop_table('channel_bindings')
    op.drop_index('ix_agent_versions_agent_id', table_name='agent_versions')
    op.drop_table('agent_versions')