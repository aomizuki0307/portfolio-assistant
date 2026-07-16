"""Configuration loader — dataclass + layered loading."""

import logging
import os
import sys
from dataclasses import dataclass
from typing import Optional

import yaml
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


@dataclass
class BotConfig:
    """Resolved bot configuration."""

    discord_token: str = ""
    dify_api_url: str = "https://api.dify.ai/v1"
    dify_api_key: str = ""
    response_max_length: int = 4000
    timeout_seconds: int = 30
    stream_update_interval: float = 2.0
    conversation_ttl_minutes: int = 60
    log_level: str = "INFO"
    log_file: str = "portfolio-assistant.log"
    embed_color: int = 0x5865F2


def _env_int(key: str, default: int) -> int:
    """Read an integer from environment."""
    val = os.getenv(key)
    if val is not None:
        try:
            return int(val)
        except ValueError:
            logger.warning("Invalid integer for %s: %s", key, val)
    return default


def _env_float(key: str, default: float) -> float:
    """Read a float from environment."""
    val = os.getenv(key)
    if val is not None:
        try:
            return float(val)
        except ValueError:
            logger.warning("Invalid float for %s: %s", key, val)
    return default


def _load_yaml_config(path: str) -> dict:
    """Load config.yaml, return empty dict on failure."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        logger.debug("Config file not found: %s", path)
        return {}
    except yaml.YAMLError as exc:
        logger.warning("Invalid YAML in %s: %s", path, exc)
        return {}


def load_config(argv: Optional[list[str]] = None) -> BotConfig:
    """Load configuration with precedence: CLI > env > YAML > defaults."""
    load_dotenv()

    config = BotConfig()

    # Layer 2: config.yaml
    yaml_data = _load_yaml_config("config.yaml")
    if yaml_data:
        dify = yaml_data.get("dify", {})
        if isinstance(dify, dict):
            config.dify_api_url = dify.get("api_url", config.dify_api_url)
            config.timeout_seconds = dify.get(
                "timeout_seconds", config.timeout_seconds
            )

        config.response_max_length = yaml_data.get(
            "response_max_length", config.response_max_length
        )
        config.stream_update_interval = yaml_data.get(
            "stream_update_interval", config.stream_update_interval
        )
        config.conversation_ttl_minutes = yaml_data.get(
            "conversation_ttl_minutes", config.conversation_ttl_minutes
        )
        config.log_level = yaml_data.get("log_level", config.log_level)
        config.log_file = yaml_data.get("log_file", config.log_file)
        config.embed_color = yaml_data.get("embed_color", config.embed_color)

    # Layer 3: environment variables (secrets always from env)
    config.discord_token = os.getenv("DISCORD_BOT_TOKEN", config.discord_token)
    config.dify_api_key = os.getenv("DIFY_API_KEY", config.dify_api_key)
    config.dify_api_url = os.getenv("DIFY_API_URL", config.dify_api_url)
    config.response_max_length = _env_int(
        "RESPONSE_MAX_LENGTH", config.response_max_length
    )
    config.timeout_seconds = _env_int("TIMEOUT_SECONDS", config.timeout_seconds)
    config.stream_update_interval = _env_float(
        "STREAM_UPDATE_INTERVAL", config.stream_update_interval
    )
    config.conversation_ttl_minutes = _env_int(
        "CONVERSATION_TTL_MINUTES", config.conversation_ttl_minutes
    )
    config.log_level = os.getenv("LOG_LEVEL", config.log_level)
    config.embed_color = _env_int("EMBED_COLOR", config.embed_color)

    # Layer 4: CLI args
    args = argv if argv is not None else sys.argv[1:]
    if "--verbose" in args:
        config.log_level = "DEBUG"

    # Validate required fields
    if not config.discord_token:
        raise ValueError(
            "DISCORD_BOT_TOKEN is required. Set it in .env or environment."
        )
    if not config.dify_api_key:
        raise ValueError(
            "DIFY_API_KEY is required. Set it in .env or environment."
        )

    return config
