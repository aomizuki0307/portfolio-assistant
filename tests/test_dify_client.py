"""Tests for Dify API client — SSE parsing, errors, edge cases."""

import json

import pytest
from aioresponses import aioresponses

from src.dify_client import (
    DifyAPIError,
    DifyClient,
    DifyConnectionError,
    DifyTimeoutError,
)


@pytest.fixture
def dify():
    return DifyClient(
        api_url="http://localhost/v1",
        api_key="app-test-key",
        timeout=10,
    )


def _make_sse(*events):
    """Build SSE byte stream from event dicts."""
    lines = []
    for event in events:
        lines.append(f"data: {json.dumps(event)}\n\n")
    return "".join(lines).encode("utf-8")


@pytest.mark.asyncio
async def test_chat_stream_parses_sse(dify):
    """Verify SSE chunks are parsed correctly."""
    sse_data = _make_sse(
        {"event": "message", "answer": "Hello", "conversation_id": "conv-1", "message_id": "msg-1"},
        {"event": "message", "answer": " World", "conversation_id": "conv-1", "message_id": "msg-1"},
        {"event": "message_end", "answer": "", "conversation_id": "conv-1", "message_id": "msg-1", "metadata": {"usage": {"tokens": 10}}},
    )

    with aioresponses() as mocked:
        mocked.post("http://localhost/v1/chat-messages", body=sse_data, status=200)

        await dify.start()
        chunks = []
        async for chunk in dify.chat_stream("Hi", user="test-user"):
            chunks.append(chunk)
        await dify.close()

    assert len(chunks) == 3
    assert chunks[0].answer == "Hello"
    assert chunks[1].answer == " World"
    assert chunks[0].conversation_id == "conv-1"


@pytest.mark.asyncio
async def test_chat_accumulates_response(dify):
    """Verify chat() accumulates the full response."""
    sse_data = _make_sse(
        {"event": "message", "answer": "Part 1 ", "conversation_id": "conv-2", "message_id": "msg-2"},
        {"event": "message", "answer": "Part 2", "conversation_id": "conv-2", "message_id": "msg-2"},
    )

    with aioresponses() as mocked:
        mocked.post("http://localhost/v1/chat-messages", body=sse_data, status=200)

        await dify.start()
        response = await dify.chat("Hello", user="test-user")
        await dify.close()

    assert response.full_text == "Part 1 Part 2"
    assert response.conversation_id == "conv-2"
    assert response.message_id == "msg-2"


@pytest.mark.asyncio
async def test_api_error_raises(dify):
    """Non-200 responses should raise DifyAPIError."""
    with aioresponses() as mocked:
        mocked.post(
            "http://localhost/v1/chat-messages",
            body='{"error": "unauthorized"}',
            status=401,
        )

        await dify.start()
        with pytest.raises(DifyAPIError) as exc_info:
            async for _ in dify.chat_stream("Hi", user="test"):
                pass
        await dify.close()

    assert exc_info.value.status == 401


@pytest.mark.asyncio
async def test_malformed_sse_skipped(dify):
    """Malformed JSON in SSE should be skipped, not crash."""
    raw = (
        b"data: {invalid json}\n\n"
        b'data: {"event": "message", "answer": "OK", "conversation_id": "c", "message_id": "m"}\n\n'
    )

    with aioresponses() as mocked:
        mocked.post("http://localhost/v1/chat-messages", body=raw, status=200)

        await dify.start()
        chunks = []
        async for chunk in dify.chat_stream("Hi", user="test"):
            chunks.append(chunk)
        await dify.close()

    assert len(chunks) == 1
    assert chunks[0].answer == "OK"


@pytest.mark.asyncio
async def test_conversation_id_passthrough(dify):
    """Conversation ID should be included in the request."""
    sse_data = _make_sse(
        {"event": "message", "answer": "Hi", "conversation_id": "existing-conv", "message_id": "m"},
    )

    with aioresponses() as mocked:
        mocked.post("http://localhost/v1/chat-messages", body=sse_data, status=200)

        await dify.start()
        async for _ in dify.chat_stream("Hi", user="test", conversation_id="existing-conv"):
            pass
        await dify.close()

    # Verify the request included conversation_id
    call = list(mocked.requests.values())[0][0]
    body = call.kwargs.get("json", {})
    if isinstance(body, str):
        body = json.loads(body)
    assert body.get("conversation_id") == "existing-conv"


@pytest.mark.asyncio
async def test_start_close_lifecycle(dify):
    """Start and close should manage session lifecycle."""
    await dify.start()
    assert dify._session is not None
    assert not dify._session.closed

    await dify.close()
    assert dify._session is None


@pytest.mark.asyncio
async def test_close_when_not_started(dify):
    """Closing without starting should not raise."""
    await dify.close()  # Should be a no-op
