"""Conversation session management with TTL expiration."""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@dataclass
class ConversationSession:
    """A single user's conversation state."""

    conversation_id: str
    last_active: datetime = field(default_factory=datetime.now)
    message_count: int = 0


class ConversationManager:
    """In-memory conversation session manager with TTL."""

    def __init__(self, ttl_minutes: int = 60):
        self._ttl = timedelta(minutes=ttl_minutes)
        self._sessions: dict[str, ConversationSession] = {}
        self._lock = asyncio.Lock()

    async def get_conversation_id(self, user_id: str) -> str:
        """Get the conversation ID for a user, or empty string if expired/absent."""
        async with self._lock:
            session = self._sessions.get(user_id)
            if session is None:
                return ""
            if datetime.now() - session.last_active > self._ttl:
                del self._sessions[user_id]
                logger.debug("Session expired for user %s", user_id)
                return ""
            return session.conversation_id

    async def set_conversation_id(self, user_id: str, conversation_id: str) -> None:
        """Store or update the conversation ID for a user."""
        async with self._lock:
            session = self._sessions.get(user_id)
            if session is not None:
                session.conversation_id = conversation_id
                session.last_active = datetime.now()
                session.message_count += 1
            else:
                self._sessions[user_id] = ConversationSession(
                    conversation_id=conversation_id,
                    message_count=1,
                )

    async def reset(self, user_id: str) -> None:
        """Remove a user's conversation session."""
        async with self._lock:
            self._sessions.pop(user_id, None)

    async def cleanup_expired(self) -> int:
        """Remove all expired sessions. Returns count of removed sessions."""
        async with self._lock:
            now = datetime.now()
            expired = [
                uid
                for uid, session in self._sessions.items()
                if now - session.last_active > self._ttl
            ]
            for uid in expired:
                del self._sessions[uid]
            if expired:
                logger.info("Cleaned up %d expired sessions", len(expired))
            return len(expired)

    @property
    def active_count(self) -> int:
        """Number of active (non-expired) sessions."""
        now = datetime.now()
        return sum(
            1
            for session in self._sessions.values()
            if now - session.last_active <= self._ttl
        )
