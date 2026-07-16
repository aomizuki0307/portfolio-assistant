"""Tests for configuration loading."""

import pytest

from src.config import BotConfig, load_config


class TestBotConfigDefaults:
    def test_default_values(self):
        config = BotConfig()
        assert config.discord_token == ""
        assert config.dify_api_url == "https://api.dify.ai/v1"
        assert config.dify_api_key == ""
        assert config.response_max_length == 4000
        assert config.timeout_seconds == 30
        assert config.stream_update_interval == 2.0
        assert config.conversation_ttl_minutes == 60
        assert config.log_level == "INFO"

    def test_default_embed_color(self):
        config = BotConfig()
        assert config.embed_color == 0x5865F2


class TestLoadConfig:
    def test_missing_discord_token_raises(self, monkeypatch):
        monkeypatch.setenv("DIFY_API_KEY", "app-test")
        with pytest.raises(ValueError, match="DISCORD_BOT_TOKEN"):
            load_config([])

    def test_missing_dify_key_raises(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "test-token")
        with pytest.raises(ValueError, match="DIFY_API_KEY"):
            load_config([])

    def test_env_vars_loaded(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok-123")
        monkeypatch.setenv("DIFY_API_KEY", "app-key-456")
        monkeypatch.setenv("DIFY_API_URL", "http://custom:8080/v1")
        monkeypatch.setenv("TIMEOUT_SECONDS", "45")
        monkeypatch.setenv("STREAM_UPDATE_INTERVAL", "1.5")

        config = load_config([])
        assert config.discord_token == "tok-123"
        assert config.dify_api_key == "app-key-456"
        assert config.dify_api_url == "http://custom:8080/v1"
        assert config.timeout_seconds == 45
        assert config.stream_update_interval == 1.5

    def test_verbose_flag_sets_debug(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok")
        monkeypatch.setenv("DIFY_API_KEY", "key")
        config = load_config(["--verbose"])
        assert config.log_level == "DEBUG"

    def test_yaml_loading(self, monkeypatch, tmp_path):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok")
        monkeypatch.setenv("DIFY_API_KEY", "key")

        yaml_content = """
dify:
  api_url: "http://yaml-host/v1"
  timeout_seconds: 60
response_max_length: 3000
stream_update_interval: 1.0
conversation_ttl_minutes: 30
log_level: WARNING
"""
        yaml_file = tmp_path / "config.yaml"
        yaml_file.write_text(yaml_content, encoding="utf-8")

        monkeypatch.chdir(tmp_path)
        config = load_config([])

        assert config.dify_api_url == "http://yaml-host/v1"
        assert config.timeout_seconds == 60
        assert config.response_max_length == 3000
        assert config.stream_update_interval == 1.0
        assert config.conversation_ttl_minutes == 30

    def test_invalid_env_int_uses_default(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok")
        monkeypatch.setenv("DIFY_API_KEY", "key")
        monkeypatch.setenv("TIMEOUT_SECONDS", "not-a-number")

        config = load_config([])
        assert config.timeout_seconds == 30  # default

    def test_invalid_env_float_uses_default(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok")
        monkeypatch.setenv("DIFY_API_KEY", "key")
        monkeypatch.setenv("STREAM_UPDATE_INTERVAL", "bad")

        config = load_config([])
        assert config.stream_update_interval == 2.0  # default

    def test_embed_color_from_env(self, monkeypatch):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "tok")
        monkeypatch.setenv("DIFY_API_KEY", "key")
        monkeypatch.setenv("EMBED_COLOR", "16711680")  # 0xFF0000

        config = load_config([])
        assert config.embed_color == 16711680
