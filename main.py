"""Entry point for portfolio-assistant Discord bot."""

import logging
import sys
from typing import Optional

from src.bot import PortfolioBot
from src.config import load_config
from src.conversation import ConversationManager
from src.dify_client import DifyClient
from src.logger import setup_logging

logger = logging.getLogger("portfolio-assistant")


def main(argv: Optional[list[str]] = None) -> int:
    """Run the portfolio assistant bot.

    Returns:
        0 on clean exit, 1 on error.
    """
    try:
        config = load_config(argv)
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    setup_logging(level=config.log_level, log_file=config.log_file)
    logger.info("=== portfolio-assistant starting ===")

    dify = DifyClient(
        api_url=config.dify_api_url,
        api_key=config.dify_api_key,
        timeout=config.timeout_seconds,
    )
    conversations = ConversationManager(
        ttl_minutes=config.conversation_ttl_minutes,
    )
    bot = PortfolioBot(
        config=config,
        dify_client=dify,
        conversation_manager=conversations,
    )

    # Register slash commands (must be done after init, before run)
    # Bind bot instance so `self` is passed to method-based callbacks
    for cmd in (bot.ask_command, bot.help_slash, bot.reset_slash):
        cmd.binding = bot
        bot.tree.add_command(cmd)

    try:
        bot.run(config.discord_token, log_handler=None)
    except Exception:
        logger.exception("Bot crashed")
        return 1

    logger.info("=== portfolio-assistant stopped ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
