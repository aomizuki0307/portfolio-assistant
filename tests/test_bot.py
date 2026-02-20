"""Tests for Discord bot core — _process_question flow with mocks."""

from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from src.bot import PortfolioBot
from src.config import BotConfig
from src.conversation import ConversationManager
from src.dify_client import (
    DifyChunk,
    DifyClient,
    DifyConnectionError,
    DifyError,
    DifyTimeoutError,
)


@pytest.fixture
def bot_config():
    return BotConfig(
        discord_token="test-token",
        dify_api_url="http://localhost/v1",
        dify_api_key="app-key",
        stream_update_interval=0.1,  # Fast for tests
        response_max_length=4000,
    )


@pytest.fixture
def mock_dify():
    client = MagicMock(spec=DifyClient)
    client.start = AsyncMock()
    client.close = AsyncMock()
    return client


@pytest.fixture
def conv_mgr():
    return ConversationManager(ttl_minutes=60)


@pytest.fixture
def bot(bot_config, mock_dify, conv_mgr):
    return PortfolioBot(
        config=bot_config,
        dify_client=mock_dify,
        conversation_manager=conv_mgr,
    )


def _make_mock_message(content="test"):
    """Create a mock Discord message with channel."""
    msg = AsyncMock()
    msg.content = content
    msg.edit = AsyncMock()
    msg.channel = AsyncMock()
    msg.channel.send = AsyncMock(return_value=msg)
    return msg


async def _async_gen(*chunks):
    """Create an async generator from chunks."""
    for chunk in chunks:
        yield chunk


class TestProcessQuestion:
    @pytest.mark.asyncio
    async def test_empty_question(self, bot):
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=_make_mock_message())

        await bot._process_question(ctx, "user-1", "")
        ctx.channel.send.assert_called_with("Please provide a question.")

    @pytest.mark.asyncio
    async def test_successful_stream(self, bot, mock_dify):
        chunks = [
            DifyChunk(event="message", answer="Hello ", conversation_id="conv-1", message_id="m1"),
            DifyChunk(event="message", answer="World", conversation_id="conv-1", message_id="m1"),
        ]
        mock_dify.chat_stream = MagicMock(return_value=_async_gen(*chunks))

        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=thinking_msg)

        await bot._process_question(ctx, "user-1", "Hi there")

        # Verify final edit used embed (content=None, embed=...)
        last_edit_call = thinking_msg.edit.call_args_list[-1]
        embed = last_edit_call.kwargs.get("embed")
        assert embed is not None
        assert "Hello World" in embed.description

    @pytest.mark.asyncio
    async def test_conversation_id_stored(self, bot, mock_dify, conv_mgr):
        chunks = [
            DifyChunk(event="message", answer="Hi", conversation_id="conv-new", message_id="m1"),
        ]
        mock_dify.chat_stream = MagicMock(return_value=_async_gen(*chunks))

        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=thinking_msg)

        await bot._process_question(ctx, "user-1", "Hello")

        stored_id = await conv_mgr.get_conversation_id("user-1")
        assert stored_id == "conv-new"

    @pytest.mark.asyncio
    async def test_timeout_error(self, bot, mock_dify):
        mock_dify.chat_stream = MagicMock(side_effect=DifyTimeoutError("timeout"))

        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=thinking_msg)

        await bot._process_question(ctx, "user-1", "Hello")

        last_edit = thinking_msg.edit.call_args_list[-1]
        assert "too long" in last_edit.kwargs.get("content", "").lower()

    @pytest.mark.asyncio
    async def test_connection_error(self, bot, mock_dify):
        mock_dify.chat_stream = MagicMock(side_effect=DifyConnectionError("refused"))

        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=thinking_msg)

        await bot._process_question(ctx, "user-1", "Hello")

        last_edit = thinking_msg.edit.call_args_list[-1]
        assert "cannot reach" in last_edit.kwargs.get("content", "").lower()

    @pytest.mark.asyncio
    async def test_generic_dify_error(self, bot, mock_dify):
        mock_dify.chat_stream = MagicMock(side_effect=DifyError("unknown"))

        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()
        ctx.channel.send = AsyncMock(return_value=thinking_msg)

        await bot._process_question(ctx, "user-1", "Hello")

        last_edit = thinking_msg.edit.call_args_list[-1]
        assert "error occurred" in last_edit.kwargs.get("content", "").lower()


class TestSafeEdit:
    @pytest.mark.asyncio
    async def test_edit_success(self, bot):
        msg = _make_mock_message()
        await bot._safe_edit(msg, "new content")
        msg.edit.assert_called_once_with(content="new content")

    @pytest.mark.asyncio
    async def test_edit_failure_no_raise(self, bot):
        import discord

        msg = _make_mock_message()
        msg.edit = AsyncMock(side_effect=discord.HTTPException(MagicMock(), "rate limited"))

        # Should not raise
        await bot._safe_edit(msg, "content")


class TestSendReply:
    @pytest.mark.asyncio
    async def test_send_to_message(self, bot):
        ctx = _make_mock_message()
        await bot._send_reply(ctx, "hello")
        ctx.channel.send.assert_called_once_with("hello")


class TestHelpCommand:
    @pytest.mark.asyncio
    async def test_help_sends_embed(self, bot):
        interaction = AsyncMock(spec=discord.Interaction)
        interaction.response = AsyncMock()
        interaction.response.send_message = AsyncMock()
        interaction.user = MagicMock()
        interaction.user.id = 12345

        await bot.help_slash.callback(bot, interaction)

        interaction.response.send_message.assert_called_once()
        call_kwargs = interaction.response.send_message.call_args.kwargs
        embed = call_kwargs.get("embed")
        assert embed is not None
        assert embed.title == "Portfolio Assistant — Help"
        assert embed.color.value == 0x5865F2

    @pytest.mark.asyncio
    async def test_help_embed_has_fields(self, bot):
        interaction = AsyncMock(spec=discord.Interaction)
        interaction.response = AsyncMock()
        interaction.response.send_message = AsyncMock()
        interaction.user = MagicMock()
        interaction.user.id = 12345

        await bot.help_slash.callback(bot, interaction)

        embed = interaction.response.send_message.call_args.kwargs["embed"]
        field_names = [f.name for f in embed.fields]
        assert "Commands" in field_names
        assert "Other Ways to Ask" in field_names
        assert "Example Questions" in field_names


class TestResetCommand:
    @pytest.mark.asyncio
    async def test_reset_clears_session(self, bot, conv_mgr):
        # Set up a conversation first
        await conv_mgr.set_conversation_id("99999", "conv-abc")
        assert await conv_mgr.get_conversation_id("99999") == "conv-abc"

        interaction = AsyncMock(spec=discord.Interaction)
        interaction.response = AsyncMock()
        interaction.response.send_message = AsyncMock()
        interaction.user = MagicMock()
        interaction.user.id = 99999

        await bot.reset_slash.callback(bot, interaction)

        # Session should be cleared
        assert await conv_mgr.get_conversation_id("99999") == ""

    @pytest.mark.asyncio
    async def test_reset_ephemeral(self, bot):
        interaction = AsyncMock(spec=discord.Interaction)
        interaction.response = AsyncMock()
        interaction.response.send_message = AsyncMock()
        interaction.user = MagicMock()
        interaction.user.id = 12345

        await bot.reset_slash.callback(bot, interaction)

        call_kwargs = interaction.response.send_message.call_args.kwargs
        assert call_kwargs.get("ephemeral") is True

    @pytest.mark.asyncio
    async def test_reset_nonexistent_session_no_error(self, bot):
        interaction = AsyncMock(spec=discord.Interaction)
        interaction.response = AsyncMock()
        interaction.response.send_message = AsyncMock()
        interaction.user = MagicMock()
        interaction.user.id = 77777

        # Should not raise even with no existing session
        await bot.reset_slash.callback(bot, interaction)
        interaction.response.send_message.assert_called_once()


class TestSendFinalEmbed:
    @pytest.mark.asyncio
    async def test_short_response_embed(self, bot):
        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()

        await bot._send_final(thinking_msg, ctx, "Short answer")

        # Should have called edit with embed, content=None
        thinking_msg.edit.assert_called_once()
        call_kwargs = thinking_msg.edit.call_args.kwargs
        assert call_kwargs.get("content") is None
        embed = call_kwargs.get("embed")
        assert embed is not None
        assert embed.description == "Short answer"
        assert embed.color.value == 0x5865F2

    @pytest.mark.asyncio
    async def test_long_response_embed_plus_plaintext(self, bot):
        thinking_msg = _make_mock_message()
        ctx = _make_mock_message()

        # Create text that exceeds 4000 chars
        part1 = "a" * 3000
        part2 = "b" * 3000
        text = part1 + "\n\n" + part2

        await bot._send_final(thinking_msg, ctx, text)

        # First chunk → embed edit
        embed_edit = thinking_msg.edit.call_args.kwargs
        assert embed_edit.get("embed") is not None
        assert embed_edit.get("content") is None

        # Overflow → plain text via channel.send
        ctx.channel.send.assert_called()


class TestSafeEditEmbed:
    @pytest.mark.asyncio
    async def test_edit_with_embed(self, bot):
        msg = _make_mock_message()
        embed = discord.Embed(description="test", color=0x5865F2)

        await bot._safe_edit_embed(msg, embed)

        msg.edit.assert_called_once_with(content=None, embed=embed)

    @pytest.mark.asyncio
    async def test_edit_embed_failure_no_raise(self, bot):
        msg = _make_mock_message()
        msg.edit = AsyncMock(
            side_effect=discord.HTTPException(MagicMock(), "error")
        )
        embed = discord.Embed(description="test")

        # Should not raise
        await bot._safe_edit_embed(msg, embed)
