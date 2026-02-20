"""Tests for conversation session management."""

import asyncio
from datetime import datetime, timedelta

import pytest

from src.conversation import ConversationManager, ConversationSession


@pytest.mark.asyncio
async def test_get_empty_returns_empty_string():
    mgr = ConversationManager(ttl_minutes=60)
    result = await mgr.get_conversation_id("unknown-user")
    assert result == ""


@pytest.mark.asyncio
async def test_set_and_get():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.set_conversation_id("user-1", "conv-abc")
    result = await mgr.get_conversation_id("user-1")
    assert result == "conv-abc"


@pytest.mark.asyncio
async def test_update_existing_session():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.set_conversation_id("user-1", "conv-1")
    await mgr.set_conversation_id("user-1", "conv-2")
    result = await mgr.get_conversation_id("user-1")
    assert result == "conv-2"

    # Check message count incremented
    session = mgr._sessions["user-1"]
    assert session.message_count == 2


@pytest.mark.asyncio
async def test_ttl_expiration():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.set_conversation_id("user-1", "conv-old")

    # Manually expire the session
    mgr._sessions["user-1"].last_active = datetime.now() - timedelta(minutes=61)

    result = await mgr.get_conversation_id("user-1")
    assert result == ""
    assert "user-1" not in mgr._sessions


@pytest.mark.asyncio
async def test_reset():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.set_conversation_id("user-1", "conv-abc")
    await mgr.reset("user-1")
    result = await mgr.get_conversation_id("user-1")
    assert result == ""


@pytest.mark.asyncio
async def test_reset_nonexistent():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.reset("no-such-user")  # Should not raise


@pytest.mark.asyncio
async def test_cleanup_expired():
    mgr = ConversationManager(ttl_minutes=60)
    await mgr.set_conversation_id("user-active", "conv-1")
    await mgr.set_conversation_id("user-expired", "conv-2")

    # Expire one session
    mgr._sessions["user-expired"].last_active = datetime.now() - timedelta(minutes=61)

    removed = await mgr.cleanup_expired()
    assert removed == 1
    assert "user-expired" not in mgr._sessions
    assert "user-active" in mgr._sessions


@pytest.mark.asyncio
async def test_active_count():
    mgr = ConversationManager(ttl_minutes=60)
    assert mgr.active_count == 0

    await mgr.set_conversation_id("user-1", "conv-1")
    await mgr.set_conversation_id("user-2", "conv-2")
    assert mgr.active_count == 2

    mgr._sessions["user-2"].last_active = datetime.now() - timedelta(minutes=61)
    assert mgr.active_count == 1


@pytest.mark.asyncio
async def test_concurrent_access():
    """Multiple concurrent get/set operations should not corrupt state."""
    mgr = ConversationManager(ttl_minutes=60)

    async def setter(user_id, conv_id):
        await mgr.set_conversation_id(user_id, conv_id)

    # Run many concurrent operations
    tasks = [setter(f"user-{i}", f"conv-{i}") for i in range(50)]
    await asyncio.gather(*tasks)

    assert mgr.active_count == 50
    for i in range(50):
        result = await mgr.get_conversation_id(f"user-{i}")
        assert result == f"conv-{i}"
