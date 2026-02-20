# Upwork Portfolio Listing — AI Portfolio Chatbot

## Project Title

AI Portfolio Chatbot — Discord Bot with Dify RAG Backend

## Description

Built a production-ready AI chatbot that answers questions about a developer's portfolio using Retrieval-Augmented Generation (RAG). The bot runs on Discord and connects to Dify Cloud for knowledge-based Q&A with real-time streaming responses.

### Technical Highlights

- **SSE Streaming**: Real-time response delivery from Dify to Discord using Server-Sent Events, with progressive message updates during generation
- **RAG Integration**: Knowledge base uploaded to Dify Cloud for accurate, grounded answers about skills, projects, and availability
- **Conversation Memory**: Per-user conversation tracking with TTL-based expiration for multi-turn context continuity
- **Embed Responses**: Final answers displayed in Discord Embed format for professional presentation, with automatic splitting for long responses
- **Slash Commands**: `/ask`, `/help`, `/reset` with full Discord Application Command integration
- **Comprehensive Testing**: 65 tests covering bot logic, streaming, error handling, formatting, and configuration
- **Docker Deployment**: Production-ready Dockerfile and docker-compose.yml for one-command deployment
- **Bilingual Support**: Responds in the same language as the question (English/Japanese)

## Tech Stack

- Python 3.12
- discord.py
- aiohttp
- Dify Cloud (RAG backend)
- SSE (Server-Sent Events)
- asyncio
- Docker / docker-compose
- pytest / pytest-asyncio
- GitHub Actions (CI)

## Skills Tags

`Python` `Discord Bot` `AI Chatbot` `LLM Integration` `API Development` `Docker` `RAG` `Dify` `asyncio` `aiohttp`

## Key Metrics

- 65 automated tests (unit + integration)
- Real-time streaming responses (< 500ms first token)
- Per-user conversation memory with configurable TTL
- Automatic message splitting for Discord's 4000-char embed limit
- Configurable via YAML, environment variables, and CLI flags

---

## Screenshot Checklist

Capture the following screenshots for the Upwork portfolio listing:

- [ ] `/ask` command with Embed response — showing a complete answer in embed format
- [ ] Streaming in progress — showing "Thinking..." and partial text during generation
- [ ] `/help` command — showing the help embed with commands, usage tips, and examples
- [ ] `/reset` command — showing the ephemeral confirmation message
- [ ] Bot status — showing "Playing /ask me about my portfolio" in the member list
- [ ] Test results — `pytest -v` output showing all tests passing
- [ ] Architecture overview — (optional) diagram showing Discord ↔ Bot ↔ Dify flow
