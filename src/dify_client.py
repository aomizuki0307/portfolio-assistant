"""Async Dify API client with SSE streaming support."""

import json
import logging
from dataclasses import dataclass, field
from typing import AsyncGenerator, Optional

import aiohttp

logger = logging.getLogger(__name__)


# --- Exceptions ---

class DifyError(Exception):
    """Base exception for Dify API errors."""


class DifyAPIError(DifyError):
    """Dify returned an error response."""

    def __init__(self, status: int, message: str):
        self.status = status
        super().__init__(f"Dify API error {status}: {message}")


class DifyTimeoutError(DifyError):
    """Request to Dify timed out."""


class DifyConnectionError(DifyError):
    """Could not connect to Dify."""


# --- Data classes ---

@dataclass
class DifyChunk:
    """A single SSE chunk from Dify streaming response."""

    event: str = ""
    answer: str = ""
    conversation_id: str = ""
    message_id: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class DifyResponse:
    """Accumulated response from Dify chat."""

    full_text: str = ""
    conversation_id: str = ""
    message_id: str = ""
    metadata: dict = field(default_factory=dict)


# --- Client ---

class DifyClient:
    """Async client for Dify Chat Messages API with SSE streaming."""

    def __init__(
        self,
        api_url: str,
        api_key: str,
        timeout: int = 30,
    ):
        self._api_url = api_url.rstrip("/")
        self._api_key = api_key
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._session: Optional[aiohttp.ClientSession] = None

    async def start(self) -> None:
        """Create the HTTP session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self._timeout)

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    async def chat_stream(
        self,
        query: str,
        user: str,
        conversation_id: str = "",
        inputs: Optional[dict] = None,
    ) -> AsyncGenerator[DifyChunk, None]:
        """Stream chat response from Dify as SSE chunks.

        Args:
            query: The user's question.
            user: Unique user identifier.
            conversation_id: Existing conversation ID for continuity.
            inputs: Additional input variables for Dify.

        Yields:
            DifyChunk for each SSE data event.

        Raises:
            DifyAPIError: On non-2xx response.
            DifyTimeoutError: On request timeout.
            DifyConnectionError: On connection failure.
        """
        if self._session is None or self._session.closed:
            await self.start()

        assert self._session is not None  # satisfied by start()
        url = f"{self._api_url}/chat-messages"
        payload = {
            "inputs": inputs or {},
            "query": query,
            "response_mode": "streaming",
            "user": user,
        }
        if conversation_id:
            payload["conversation_id"] = conversation_id

        try:
            async with self._session.post(
                url, json=payload, headers=self._headers()
            ) as response:
                if response.status != 200:
                    body = await response.text()
                    raise DifyAPIError(response.status, body)

                async for line in response.content:
                    decoded = line.decode("utf-8", errors="replace").strip()
                    if not decoded or decoded.startswith(":"):
                        continue
                    if not decoded.startswith("data: "):
                        continue

                    json_str = decoded[6:]  # Strip "data: " prefix
                    try:
                        data = json.loads(json_str)
                    except json.JSONDecodeError:
                        logger.warning("Malformed SSE JSON: %s", json_str[:200])
                        continue

                    chunk = DifyChunk(
                        event=data.get("event", ""),
                        answer=data.get("answer", ""),
                        conversation_id=data.get("conversation_id", ""),
                        message_id=data.get("message_id", ""),
                        metadata=data.get("metadata", {}),
                    )
                    yield chunk

        except aiohttp.ServerTimeoutError as exc:
            raise DifyTimeoutError(f"Dify request timed out: {exc}") from exc
        except aiohttp.ClientConnectorError as exc:
            raise DifyConnectionError(f"Cannot connect to Dify: {exc}") from exc
        except DifyAPIError:
            raise
        except aiohttp.ClientError as exc:
            raise DifyConnectionError(f"Dify connection error: {exc}") from exc

    async def chat(
        self,
        query: str,
        user: str,
        conversation_id: str = "",
        inputs: Optional[dict] = None,
    ) -> DifyResponse:
        """Send a chat message and return the full accumulated response.

        Convenience wrapper around chat_stream().
        """
        full_text = ""
        conv_id = ""
        msg_id = ""
        metadata: dict = {}

        async for chunk in self.chat_stream(query, user, conversation_id, inputs):
            full_text += chunk.answer
            if chunk.conversation_id:
                conv_id = chunk.conversation_id
            if chunk.message_id:
                msg_id = chunk.message_id
            if chunk.metadata:
                metadata = chunk.metadata

        return DifyResponse(
            full_text=full_text,
            conversation_id=conv_id,
            message_id=msg_id,
            metadata=metadata,
        )
