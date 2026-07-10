"""agent_engine_schema

Revision ID: a1b2c3d4e5f6
Revises: a5f9a9753617
Create Date: 2026-07-02 22:45:38.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = 'a5f9a9753617'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE SCHEMA IF NOT EXISTS flue")

    op.create_table('agents',
        sa.Column('id', sa.Text(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('model', sa.Text(), server_default='mimo-v2.5', nullable=False),
        sa.Column('instructions', sa.Text(), server_default='You are a helpful assistant.', nullable=False),
        sa.Column('channels', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('tools', postgresql.JSONB(), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table('agent_channel_configs',
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('channel_kind', sa.Text(), nullable=False),
        sa.Column('config', postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('enabled', sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('agent_id', 'channel_kind')
    )

    op.create_table('agent_instances',
        sa.Column('instance_key', sa.Text(), nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('model', sa.Text(), nullable=False),
        sa.Column('instructions', sa.Text(), server_default='', nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('instance_key'),
        schema='flue'
    )

    op.create_table('conversation_turns',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('instance_key', sa.Text(), nullable=False),
        sa.Column('role', sa.Text(), sa.CheckConstraint("role IN ('system', 'user', 'assistant', 'tool')"), nullable=False),
        sa.Column('content', sa.Text(), server_default='', nullable=False),
        sa.Column('model', sa.Text(), nullable=True),
        sa.Column('tool_calls', postgresql.JSONB(), nullable=True),
        sa.Column('tool_results', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['instance_key'], ['flue.agent_instances.instance_key'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='flue'
    )

    op.create_index(op.f('ix_conversation_turns_instance'), 'conversation_turns', ['instance_key', 'created_at'], schema='flue')

    op.create_table('workflow_runs',
        sa.Column('run_id', sa.Text(), nullable=False),
        sa.Column('workflow_name', sa.Text(), nullable=False),
        sa.Column('status', sa.Text(), server_default='pending', nullable=False),
        sa.Column('org_id', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=True),
        sa.Column('input', postgresql.JSONB(), nullable=True),
        sa.Column('output', postgresql.JSONB(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('started_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('finished_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('run_id'),
        schema='flue'
    )

    op.create_index(op.f('ix_workflow_runs_org'), 'workflow_runs', ['org_id', 'workflow_name', 'started_at'], schema='flue')


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_workflow_runs_org'), table_name='workflow_runs', schema='flue')
    op.drop_table('workflow_runs', schema='flue')
    op.drop_index(op.f('ix_conversation_turns_instance'), table_name='conversation_turns', schema='flue')
    op.drop_table('conversation_turns', schema='flue')
    op.drop_table('agent_instances', schema='flue')
    op.drop_table('agent_channel_configs')
    op.drop_table('agents')
    op.execute("DROP SCHEMA IF EXISTS flue")
