from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def seed_control_plane_dev_data(session: AsyncSession) -> None:
    await session.execute(
        text(
            """
            INSERT INTO agents (id, name, model, instructions, channels, tools, created_at, updated_at)
            VALUES (:agent_id, :name, :model, :instructions, '[]'::jsonb, '[]'::jsonb, NOW(), NOW())
            ON CONFLICT (id) DO NOTHING
            """
        ),
        {
            "agent_id": "local:demo-agent",
            "name": "Demo Agent",
            "model": "mimo-v2.5",
            "instructions": "You are a helpful assistant.",
        },
    )

    await session.execute(
        text(
            """
            INSERT INTO agent_versions (
                id, agent_id, version_number, status, model, instructions, skills, tools,
                channel_policy, sandbox_policy, budget_policy, publish_allowed,
                publish_blocked_reasons, publish_warnings, policy_revision, created_at, updated_at
            )
            VALUES (
                :version_id, :agent_id, 1, 'active', :model, :instructions, '[]'::jsonb, CAST(:tools AS jsonb),
                CAST(:channel_policy AS jsonb), CAST(:sandbox_policy AS jsonb), CAST(:budget_policy AS jsonb), true,
                '[]'::jsonb, '["dev-seeded"]'::jsonb, 'dev-seed-v1', NOW(), NOW()
            )
            ON CONFLICT (id) DO NOTHING
            """
        ),
        {
            "version_id": "ver:local:demo-agent:1",
            "agent_id": "local:demo-agent",
            "model": "mimo-v2.5",
            "instructions": "You are a helpful assistant.",
            "tools": '[{"tool_key":"pachca_reply","tool_kind":"custom","status":"ready","binding":{"access_token":"dev-pachca-token"}}]',
            "channel_policy": '{"kind":"web","mode":"follow_in_thread","can_stream":true}',
            "sandbox_policy": '{"kind":"virtual","network_policy":"restricted"}',
            "budget_policy": '{"class":"dev","soft_limit_tokens":20000,"hard_limit_tokens":40000,"max_tool_calls":8,"max_runtime_ms":120000,"warning_thresholds":[10000,15000]}'
        },
    )

    await session.execute(
        text(
            """
            INSERT INTO channel_bindings (
                agent_id, channel_kind, external_chat_id, external_user_id, bot_id,
                signing_secret, pachca_org_id, agent_version_id, tool_bindings, enabled
            )
            SELECT :agent_id, 'pachca', :chat_id, NULL, 'dev-bot',
                   :signing_secret, 'dev-org', :version_id, CAST(:tool_bindings AS jsonb), true
            WHERE NOT EXISTS (
                SELECT 1 FROM channel_bindings WHERE agent_id = :agent_id AND channel_kind = 'pachca' AND external_chat_id = :chat_id
            )
            """
        ),
        {
            "agent_id": "local:demo-agent",
            "chat_id": "12345",
            "signing_secret": "dev-pachca-signing-secret",
            "version_id": "ver:local:demo-agent:1",
            "tool_bindings": '[{"tool_key":"pachca_reply","tool_kind":"custom","status":"ready","binding":{"access_token":"dev-pachca-token"}}]'
        },
    )

    await session.commit()
