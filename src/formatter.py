"""Discord message formatting and splitting utilities."""

DISCORD_MESSAGE_LIMIT = 2000


def split_message(text: str, limit: int = 1950) -> list[str]:
    """Split text into chunks that fit within Discord's message limit.

    Splits at paragraph breaks, line breaks, sentence ends, or spaces.
    Handles code block continuity across splits.

    Args:
        text: The text to split.
        limit: Maximum characters per chunk (default 1950 for safety margin).

    Returns:
        List of text chunks, each within the limit.
    """
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    remaining = text

    while remaining:
        if len(remaining) <= limit:
            chunks.append(remaining)
            break

        # Find best split point within limit
        split_at = _find_split_point(remaining, limit)
        chunk = remaining[:split_at]
        remaining = remaining[split_at:].lstrip("\n")

        # Handle code block continuity
        open_blocks = chunk.count("```")
        if open_blocks % 2 == 1:
            # Unclosed code block — close it in this chunk, reopen in next
            chunk += "\n```"
            remaining = "```\n" + remaining

        chunks.append(chunk)

    return chunks


def _find_split_point(text: str, limit: int) -> int:
    """Find the best position to split text at, within limit."""
    # Try split priorities: \n\n, \n, ". ", " "
    for separator in ("\n\n", "\n", ". ", " "):
        pos = text.rfind(separator, 0, limit)
        if pos > limit // 4:  # Don't split too early
            return pos + len(separator)

    # Fallback: hard split at limit
    return limit


def format_response(text: str) -> str:
    """Clean up response text for Discord.

    Strips excessive whitespace and ensures code blocks are closed.
    """
    # Collapse 3+ consecutive newlines into 2
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")

    text = text.strip()

    # Ensure code blocks are closed
    if text.count("```") % 2 == 1:
        text += "\n```"

    return text


DISCORD_EMBED_SAFE_LIMIT = 4000


def split_embed_message(text: str, limit: int = 4000) -> list[str]:
    """Split text for Embed display.

    Index 0 goes into Embed description; remaining chunks are sent as
    plain-text follow-up messages.  Re-uses the same split-point and
    code-block continuity logic as *split_message*.
    """
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    remaining = text

    while remaining:
        if len(remaining) <= limit:
            chunks.append(remaining)
            break

        split_at = _find_split_point(remaining, limit)
        chunk = remaining[:split_at]
        remaining = remaining[split_at:].lstrip("\n")

        open_blocks = chunk.count("```")
        if open_blocks % 2 == 1:
            chunk += "\n```"
            remaining = "```\n" + remaining

        chunks.append(chunk)

    return chunks


def truncate_with_notice(text: str, limit: int = DISCORD_MESSAGE_LIMIT) -> str:
    """Truncate text and append a notice if it exceeds the limit.

    Args:
        text: Text to potentially truncate.
        limit: Maximum length.

    Returns:
        Original text if within limit, or truncated text with notice.
    """
    if len(text) <= limit:
        return text

    notice = "\n... (truncated)"
    return text[: limit - len(notice)] + notice
