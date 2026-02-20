"""Discord bot core — slash commands, mention handling, streaming responses."""

import logging
import time
from typing import Optional, Union

import discord
from discord import app_commands
from discord.ext import commands, tasks

from src.config import BotConfig
from src.conversation import ConversationManager
from src.dify_client import (
    DifyClient,
    DifyConnectionError,
    DifyError,
    DifyTimeoutError,
)
from src.formatter import (
    format_response,
    split_embed_message,
    truncate_with_notice,
)

logger = logging.getLogger(__name__)


class PortfolioBot(commands.Bot):
    """Discord bot that answers portfolio questions using Dify."""

    def __init__(
        self,
        config: BotConfig,
        dify_client: DifyClient,
        conversation_manager: ConversationManager,
    ):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

        self.config = config
        self.dify = dify_client
        self.conversations = conversation_manager

    async def setup_hook(self) -> None:
        """Called when the bot is starting up."""
        await self.dify.start()
        await self.tree.sync()
        self.cleanup_task.start()
        logger.info("Bot setup complete — commands synced")

    async def on_ready(self) -> None:
        """Called when the bot is connected and ready."""
        await self.change_presence(
            activity=discord.Game(name="/ask me about my portfolio")
        )
        logger.info(
            "Connected as %s (ID: %s) — serving %d guild(s)",
            self.user,
            self.user.id if self.user else "?",
            len(self.guilds),
        )

    async def close(self) -> None:
        """Clean shutdown."""
        self.cleanup_task.cancel()
        await self.dify.close()
        await super().close()
        logger.info("Bot shut down cleanly")

    # --- Slash command ---

    @app_commands.command(name="ask", description="Ask a question about the portfolio")
    @app_commands.describe(question="Your question")
    async def ask_command(
        self, interaction: discord.Interaction, question: str
    ) -> None:
        """Handle /ask slash command."""
        await interaction.response.defer()
        author = str(interaction.user.id)
        try:
            await self._process_question(interaction, author, question)
        except Exception:
            logger.exception("Unhandled error in /ask")
            try:
                await interaction.followup.send(
                    "An unexpected error occurred. Please try again later."
                )
            except discord.HTTPException:
                pass

    # --- /help command ---

    @app_commands.command(name="help", description="Show how to use this bot")
    async def help_slash(self, interaction: discord.Interaction) -> None:
        """Display a help embed with bot usage instructions."""
        embed = discord.Embed(
            title="Portfolio Assistant — Help",
            description="I answer questions about Tomoyuki's skills, projects, and availability.",
            color=self.config.embed_color,
        )
        embed.add_field(
            name="Commands",
            value=(
                "`/ask <question>` — Ask about skills, projects, or availability\n"
                "`/help` — Show this help message\n"
                "`/reset` — Clear your conversation history"
            ),
            inline=False,
        )
        embed.add_field(
            name="Other Ways to Ask",
            value="You can also **@mention** me in a channel or **DM** me directly.",
            inline=False,
        )
        embed.add_field(
            name="Example Questions",
            value=(
                "• What projects have you built?\n"
                "• Do you have experience with Discord bots?\n"
                "• What's your hourly rate?\n"
                "• Can you work on an existing codebase?"
            ),
            inline=False,
        )
        await interaction.response.send_message(embed=embed)

    # --- /reset command ---

    @app_commands.command(name="reset", description="Clear your conversation history")
    async def reset_slash(self, interaction: discord.Interaction) -> None:
        """Reset the user's conversation session."""
        user_id = str(interaction.user.id)
        await self.conversations.reset(user_id)
        await interaction.response.send_message(
            "Conversation history cleared. Start fresh with `/ask`!",
            ephemeral=True,
        )

    # --- Message handling ---

    async def on_message(self, message: discord.Message) -> None:
        """Handle mentions and DMs."""
        if message.author.bot:
            return

        question: Optional[str] = None

        # Bot mentioned in a guild
        if self.user and self.user.mentioned_in(message) and message.guild:
            question = message.content
            # Strip the mention
            for mention_str in (f"<@{self.user.id}>", f"<@!{self.user.id}>"):
                question = question.replace(mention_str, "")
            question = question.strip()

        # DM
        elif isinstance(message.channel, discord.DMChannel):
            question = message.content.strip()

        if question:
            author = str(message.author.id)
            await self._process_question(message, author, question)

        await self.process_commands(message)

    # --- Core processing ---

    async def _process_question(
        self,
        ctx: Union[discord.Interaction, discord.Message],
        author: str,
        question: str,
    ) -> None:
        """Process a question: stream from Dify, update Discord message."""
        if not question:
            await self._send_reply(ctx, "Please provide a question.")
            return

        # Send initial "Thinking..." message
        thinking_msg = await self._send_reply(ctx, "Thinking...")

        if thinking_msg is None:
            return

        # Get existing conversation
        conversation_id = await self.conversations.get_conversation_id(author)

        try:
            accumulated = ""
            last_edit = time.monotonic()
            new_conversation_id = ""

            async for chunk in self.dify.chat_stream(
                query=question,
                user=author,
                conversation_id=conversation_id,
            ):
                accumulated += chunk.answer
                if chunk.conversation_id:
                    new_conversation_id = chunk.conversation_id

                # Edit message at interval to show streaming progress
                now = time.monotonic()
                if now - last_edit >= self.config.stream_update_interval:
                    display = truncate_with_notice(
                        accumulated + " ...", self.config.response_max_length
                    )
                    await self._safe_edit(thinking_msg, display)
                    last_edit = now

            # Final response
            if not accumulated:
                await self._safe_edit(thinking_msg, "No response received from AI.")
                return

            final_text = format_response(accumulated)

            # Store conversation for continuity
            if new_conversation_id:
                await self.conversations.set_conversation_id(
                    author, new_conversation_id
                )

            # Send final response (split if needed)
            await self._send_final(thinking_msg, ctx, final_text)

        except DifyTimeoutError:
            logger.warning("Dify timeout for user %s", author)
            await self._safe_edit(
                thinking_msg,
                "The AI is taking too long to respond. Please try again.",
            )
        except DifyConnectionError:
            logger.error("Cannot connect to Dify")
            await self._safe_edit(
                thinking_msg,
                "Cannot reach the AI service. Please try again later.",
            )
        except DifyError as exc:
            logger.error("Dify error: %s", exc)
            await self._safe_edit(
                thinking_msg,
                "An error occurred while processing your question. Please try again.",
            )

    # --- Helpers ---

    async def _send_reply(
        self,
        ctx: Union[discord.Interaction, discord.Message],
        content: str,
    ) -> Optional[discord.Message]:
        """Send initial reply, handling both interactions and messages."""
        try:
            if isinstance(ctx, discord.Interaction):
                return await ctx.followup.send(content)
            else:
                return await ctx.channel.send(content)
        except discord.HTTPException as exc:
            logger.error("Failed to send reply: %s", exc)
            return None

    async def _safe_edit(self, message: discord.Message, content: str) -> None:
        """Edit a message with rate limit handling."""
        try:
            await message.edit(content=content)
        except discord.HTTPException as exc:
            logger.debug("Failed to edit message: %s", exc)

    async def _safe_edit_embed(
        self, message: discord.Message, embed: discord.Embed
    ) -> None:
        """Replace message content with an embed."""
        try:
            await message.edit(content=None, embed=embed)
        except discord.HTTPException as exc:
            logger.debug("Failed to edit message with embed: %s", exc)

    async def _send_final(
        self,
        thinking_msg: discord.Message,
        ctx: Union[discord.Interaction, discord.Message],
        text: str,
    ) -> None:
        """Send the final response as an embed, splitting if needed."""
        chunks = split_embed_message(text)
        if not chunks:
            return

        # First chunk → Embed
        embed = discord.Embed(
            description=chunks[0],
            color=self.config.embed_color,
        )
        await self._safe_edit_embed(thinking_msg, embed)

        # Remaining chunks → plain text
        channel = (
            ctx.channel
            if isinstance(ctx, discord.Message)
            else ctx.channel
        )
        if channel is None:
            return

        for chunk in chunks[1:]:
            try:
                await channel.send(chunk)
            except discord.HTTPException as exc:
                logger.error("Failed to send message chunk: %s", exc)
                break

    # --- Background tasks ---

    @tasks.loop(minutes=10)
    async def cleanup_task(self) -> None:
        """Periodically remove expired conversation sessions."""
        removed = await self.conversations.cleanup_expired()
        if removed:
            logger.debug("Cleanup: removed %d expired sessions", removed)

    @cleanup_task.before_loop
    async def before_cleanup(self) -> None:
        """Wait until the bot is ready before starting cleanup."""
        await self.wait_until_ready()
