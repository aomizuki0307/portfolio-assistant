"""Tests for Discord message formatting and splitting."""

import pytest

from src.formatter import (
    DISCORD_EMBED_SAFE_LIMIT,
    DISCORD_MESSAGE_LIMIT,
    format_response,
    split_embed_message,
    split_message,
    truncate_with_notice,
)


class TestSplitMessage:
    def test_short_message_no_split(self):
        result = split_message("Hello world")
        assert result == ["Hello world"]

    def test_exact_limit_no_split(self):
        text = "a" * 1950
        result = split_message(text, limit=1950)
        assert result == [text]

    def test_split_at_paragraph(self):
        part1 = "a" * 1000
        part2 = "b" * 1000
        text = part1 + "\n\n" + part2
        result = split_message(text, limit=1050)
        assert len(result) == 2
        assert result[0].startswith("a")
        assert result[1].startswith("b")

    def test_split_at_newline(self):
        part1 = "a" * 1000
        part2 = "b" * 1000
        text = part1 + "\n" + part2
        result = split_message(text, limit=1050)
        assert len(result) == 2

    def test_split_at_sentence(self):
        part1 = "a" * 1000
        part2 = "b" * 1000
        text = part1 + ". " + part2
        result = split_message(text, limit=1050)
        assert len(result) == 2

    def test_code_block_continuity(self):
        text = "```python\n" + "x = 1\n" * 300 + "```"
        result = split_message(text, limit=500)
        # Each chunk should have balanced code blocks
        for chunk in result:
            assert chunk.count("```") % 2 == 0

    def test_empty_string(self):
        assert split_message("") == [""]

    def test_multiple_splits(self):
        text = "word " * 1000  # ~5000 chars
        result = split_message(text, limit=1000)
        assert len(result) >= 5
        for chunk in result:
            assert len(chunk) <= 1010  # Allow small overflow from code block closing


class TestFormatResponse:
    def test_strips_whitespace(self):
        assert format_response("  hello  ") == "hello"

    def test_collapses_newlines(self):
        result = format_response("a\n\n\n\nb")
        assert result == "a\n\nb"

    def test_closes_unclosed_code_block(self):
        result = format_response("```python\ncode here")
        assert result.endswith("```")
        assert result.count("```") == 2

    def test_already_closed_code_block(self):
        text = "```python\ncode\n```"
        result = format_response(text)
        assert result.count("```") == 2


class TestSplitEmbedMessage:
    def test_short_text_no_split(self):
        result = split_embed_message("Hello world")
        assert result == ["Hello world"]

    def test_within_limit_no_split(self):
        text = "a" * 4000
        result = split_embed_message(text, limit=4000)
        assert result == [text]

    def test_over_limit_splits(self):
        part1 = "a" * 3000
        part2 = "b" * 3000
        text = part1 + "\n\n" + part2
        result = split_embed_message(text, limit=4000)
        assert len(result) == 2
        assert result[0].startswith("a")
        assert result[1].startswith("b")

    def test_code_block_continuity(self):
        text = "```python\n" + "x = 1\n" * 800 + "```"
        result = split_embed_message(text, limit=2000)
        for chunk in result:
            assert chunk.count("```") % 2 == 0

    def test_default_limit_is_4000(self):
        assert DISCORD_EMBED_SAFE_LIMIT == 4000

    def test_empty_string(self):
        assert split_embed_message("") == [""]


class TestTruncateWithNotice:
    def test_short_text_unchanged(self):
        assert truncate_with_notice("hello", 100) == "hello"

    def test_long_text_truncated(self):
        text = "a" * 2100
        result = truncate_with_notice(text, 2000)
        assert len(result) == 2000
        assert result.endswith("... (truncated)")

    def test_exact_limit(self):
        text = "a" * 2000
        result = truncate_with_notice(text, 2000)
        assert result == text  # No truncation needed
