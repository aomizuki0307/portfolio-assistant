# Portfolio Assistant

[![tests](https://github.com/aomizuki0307/portfolio-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/aomizuki0307/portfolio-assistant/actions/workflows/tests.yml)

An AI-powered Discord chatbot that answers questions about a developer's freelance portfolio using Retrieval-Augmented Generation (RAG). Built with [Dify](https://dify.ai/) as the knowledge-based backend and real-time SSE streaming.

![Discord /help command](docs/discord-help-embed.png)

## Features

- **Slash Commands** — `/ask`, `/help`, `/reset` with full Discord Application Command integration
- **SSE Streaming** — responses stream in real-time via Server-Sent Events, with progressive message updates
- **Embed Responses** — final answers displayed in Discord Embed format for professional presentation
- **RAG Integration** — knowledge base powered by Dify Cloud for accurate, grounded answers
- **Conversation Memory** — per-user session tracking with configurable TTL for multi-turn context
- **Bilingual Support** — responds in the same language as the question (English / Japanese)
- **Mention & DM** — also responds to @mentions and direct messages
- **Graceful Error Handling** — friendly messages on timeout, connection failure, or API errors
- **Code Block-Aware Splitting** — long responses split correctly across messages, preserving code fences

## Architecture

```
Discord User
    |
    v
PortfolioBot (discord.py)
    |
    |-- /ask   -> stream question to Dify, display as Embed
    |-- /help  -> show usage guide (Embed)
    |-- /reset -> clear conversation session (ephemeral)
    |
    |-- ConversationManager (in-memory, TTL-based)
    |
    +-- DifyClient (aiohttp, SSE streaming)
            |
            v
        Dify Cloud (/v1/chat-messages)
            |
            v
        Knowledge Base (RAG)
```

## Database Schema (Discord Scraper Example)

This project includes a sample SQLite relational schema designed for Discord server data extraction — rules, discussions, and voting results stored in a normalized database.

See [`docs/discord-scraper-schema.sql`](docs/discord-scraper-schema.sql) for the full schema and [`docs/discord-scraper-erd.md`](docs/discord-scraper-erd.md) for the ER diagram.

```mermaid
erDiagram
    servers        ||--o{ channels       : "has"
    channels       ||--o{ items          : "contains"
    items          ||--o{ comments       : "discussed in"
    items          ||--o{ voting_rounds  : "voted on"
    users          ||--o{ comments       : "authored"
    users          ||--o{ votes          : "cast"
    voting_rounds  ||--o{ votes          : "tallied in"
    comments       ||--o{ attachments    : "attached to"
    comments       o|--o| comments       : "replies to"
```

**8 tables** — servers, channels, users, items, comments, voting\_rounds, votes, attachments
**1 view** — `vote_summary` (auto-computed percentages per round)

## Prerequisites

- Python 3.12+
- A [Dify](https://dify.ai/) application (Cloud or self-hosted)
- A Discord bot token ([Developer Portal](https://discord.com/developers/applications))

## Quick Start

```bash
# Clone and enter the project
cd portfolio-assistant

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and edit environment variables
cp .env.example .env
# Edit .env with your DISCORD_BOT_TOKEN and DIFY_API_KEY

# Run the bot
python main.py
```

## Discord Setup

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application and navigate to **Bot**
3. Enable **Message Content Intent** under Privileged Gateway Intents
4. Copy the bot token
5. Invite the bot using **OAuth2 > URL Generator**:
   - Scopes: `bot`, `applications.commands`
   - Permissions: `Send Messages`, `Read Message History`

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DISCORD_BOT_TOKEN` | Yes | -- | Discord bot token |
| `DIFY_API_KEY` | Yes | -- | Dify application API key |
| `DIFY_API_URL` | No | `https://api.dify.ai/v1` | Dify API base URL |
| `TIMEOUT_SECONDS` | No | `30` | HTTP request timeout |
| `STREAM_UPDATE_INTERVAL` | No | `2.0` | Seconds between message edits during streaming |
| `CONVERSATION_TTL_MINUTES` | No | `60` | Minutes before a session expires |
| `EMBED_COLOR` | No | `5793266` | Embed accent color (decimal integer) |
| `LOG_LEVEL` | No | `INFO` | Logging level |

### config.yaml

Settings can also be configured via `config.yaml`. Environment variables take precedence over YAML values.

## Commands

| Command | Description |
|---------|-------------|
| `/ask <question>` | Ask a question about the portfolio |
| `/help` | Show usage guide with commands, tips, and examples |
| `/reset` | Clear your conversation history and start fresh |

You can also **@mention** the bot or send a **DM** to ask questions.

## Docker Deployment

```bash
# Build and run
docker compose up -d --build

# View logs
docker compose logs -f

# Stop
docker compose down
```

## Testing

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest -v

# 65 tests covering:
#   - Bot logic (streaming, commands, error handling)
#   - Configuration loading (env, YAML, CLI, defaults)
#   - Conversation management (TTL, reset, concurrency)
#   - Dify client (SSE parsing, error mapping)
#   - Message formatting (splitting, code blocks, truncation)
```

## Tech Stack

- **Python 3.12** / asyncio
- **discord.py** — Discord bot framework
- **aiohttp** — async HTTP client for Dify API
- **Dify Cloud** — RAG backend with knowledge base
- **SSE** — Server-Sent Events for streaming responses
- **Docker** / docker-compose — containerized deployment
- **pytest** / pytest-asyncio — testing framework

## Project Structure

```
portfolio-assistant/
  src/
    bot.py           # Discord bot core, slash commands, streaming
    config.py        # Layered config loading (YAML > env > CLI)
    conversation.py  # Per-user conversation session manager
    dify_client.py   # Async Dify API client with SSE parsing
    formatter.py     # Message splitting and formatting utilities
    logger.py        # Logging setup
  tests/             # 65 automated tests
  docs/              # Dify prompt guide, Upwork listing
  knowledge_base.md  # RAG knowledge source
  config.yaml        # Default settings
  Dockerfile         # Production container
  docker-compose.yml # One-command deployment
```

## License

MIT
