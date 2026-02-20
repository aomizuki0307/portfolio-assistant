"""Shared test fixtures."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from src.config import BotConfig
from src.conversation import ConversationManager
from src.dify_client import DifyClient


@pytest.fixture(autouse=True)
def empty_env(monkeypatch):
    """Clear relevant environment variables and prevent .env loading."""
    # Prevent load_dotenv() from loading real .env file during tests
    monkeypatch.setattr("src.config.load_dotenv", lambda *a, **kw: None)
    for key in (
        "DISCORD_BOT_TOKEN",
        "DIFY_API_KEY",
        "DIFY_API_URL",
        "RESPONSE_MAX_LENGTH",
        "TIMEOUT_SECONDS",
        "STREAM_UPDATE_INTERVAL",
        "CONVERSATION_TTL_MINUTES",
        "LOG_LEVEL",
        "EMBED_COLOR",
    ):
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def sample_config():
    """A BotConfig with test values."""
    return BotConfig(
        discord_token="test-token-123",
        dify_api_url="http://localhost:8080/v1",
        dify_api_key="app-test-key-456",
        response_max_length=4000,
        timeout_seconds=30,
        stream_update_interval=2.0,
        conversation_ttl_minutes=60,
        log_level="DEBUG",
        log_file="test.log",
    )


@pytest.fixture
def mock_dify_client():
    """A mocked DifyClient."""
    client = MagicMock(spec=DifyClient)
    client.start = AsyncMock()
    client.close = AsyncMock()
    client.chat = AsyncMock()
    client.chat_stream = AsyncMock()
    return client


@pytest.fixture
def conversation_manager():
    """A fresh ConversationManager."""
    return ConversationManager(ttl_minutes=60)
