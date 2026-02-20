# Tomoyuki K. — Portfolio Information

## About Me
I am a freelance Python developer specializing in AI-powered automation solutions. I help businesses save time and reduce manual work by building intelligent bots, data pipelines, and workflow automation tools. Based in Japan (JST timezone), I provide bilingual support in Japanese and English.

## Core Skills
- **Python Development**: Automation scripts, API integration, data processing
- **AI/LLM Integration**: OpenAI, Anthropic Claude, Dify platform, RAG systems
- **Bot Development**: Discord bots, Telegram bots, custom chatbots
- **Workflow Automation**: n8n, custom Python pipelines, scheduled tasks
- **Web Scraping**: BeautifulSoup, Playwright, structured data extraction
- **Video Generation**: AI-powered content creation, automated video pipelines
- **Cloud Services**: Google Cloud Platform, Docker, GitHub Actions CI/CD
- **Data Processing**: pandas, CSV/JSON/Excel automation, report generation

## Projects

### newsbot — Automated News Digest Pipeline
An intelligent news aggregation system that automatically collects, categorizes, and summarizes news from multiple RSS/Atom feeds.
- **Features**: Multi-source feed aggregation, AI-powered categorization, daily Markdown digest generation, machine-readable JSON summary, 7-day URL deduplication
- **Tech Stack**: Python, Google News API, Natural Language Processing, GitHub Actions
- **Impact**: Reduces daily news monitoring from 1+ hours to a 5-minute digest review
- **Technical Challenge**: Implementing robust deduplication across feeds with different URL schemes and handling intermittent feed outages via tenacity retry with exponential backoff
- **Development Period**: 2 weeks (MVP), ongoing iteration
- **Why This Stack**: GitHub Actions chosen for zero-cost scheduled execution; tenacity for production-grade retry logic without custom boilerplate

### reelsbot — AI-Powered Short Video Generator
An automated content creation pipeline that generates short-form videos using AI.
- **Features**: AI script generation, automated video composition, Google Cloud integration, scheduled posting
- **Tech Stack**: Python, Google Cloud Platform, AI/ML models, FFmpeg
- **Impact**: Automates video content creation that would take 2-3 hours manually into a fully automated pipeline
- **Technical Challenge**: Orchestrating multiple AI services (script generation, TTS, image generation) into a deterministic pipeline with proper error recovery
- **Development Period**: 3 weeks
- **Why This Stack**: GCP for scalable media processing; FFmpeg for reliable cross-platform video composition

### newsbot-discord — Discord News Bot
A lightweight bot that aggregates RSS feeds and posts daily digests to Discord or Slack.
- **Features**: Discord webhook rich embeds, Slack Block Kit support, optional LLM key-point generation, Docker deployment
- **Tech Stack**: Python, discord.py, aiohttp, Docker
- **Impact**: Keeps team channels automatically updated with relevant industry news
- **Technical Challenge**: Designing a unified output adapter pattern that renders the same digest to both Discord (embeds) and Slack (Block Kit) without duplicating logic
- **Development Period**: 1 week
- **Why This Stack**: discord.py for native async Discord support; aiohttp for non-blocking HTTP; Docker for one-command deployment

### portfolio-assistant — AI Portfolio Chatbot (This Bot!)
An AI-powered chatbot that answers questions about my skills and projects, built with Dify and Discord.
- **Features**: RAG-based Q&A, SSE streaming responses, per-user conversation memory with TTL, slash commands, embed-formatted answers
- **Tech Stack**: Python 3.12, Dify Cloud, discord.py, aiohttp, SSE streaming, asyncio, Docker, pytest
- **Impact**: Demonstrates real-world AI chatbot development capability with production-grade patterns
- **Technical Challenge**: Implementing real-time SSE streaming from Dify to Discord with progressive message edits, handling rate limits and message size constraints gracefully
- **Development Period**: 2 weeks
- **Why This Stack**: Dify for managed RAG pipeline (no vector DB ops needed); discord.py for full bot lifecycle management; SSE for low-latency streaming without WebSocket overhead

## Work Style
- **Timezone**: JST (UTC+9), flexible with async communication
- **Communication**: Text-based, responsive within 24 hours
- **Delivery**: Clean, tested, well-documented code with comprehensive README
- **Version Control**: Git, GitHub with CI/CD pipelines
- **Quality**: All projects include automated tests and structured logging

## What I Can Do For You
1. **Automate repetitive tasks** — Save hours weekly with custom Python scripts
2. **Build AI chatbots** — Customer support bots, FAQ bots, internal assistants
3. **Create data pipelines** — Scrape, transform, and report data automatically
4. **Integrate APIs** — Connect your tools and services seamlessly
5. **Deploy reliably** — Docker, GitHub Actions, scheduled automation

## Technical Details

### Discord.py Patterns
- Async command handling with `discord.py` `commands.Bot` + `app_commands`
- Streaming message updates using progressive `message.edit()` calls
- Per-user conversation state management with TTL-based expiration
- Graceful error handling for rate limits and HTTP failures

### Dify RAG Integration
- SSE (Server-Sent Events) streaming for real-time response delivery
- Conversation ID tracking for multi-turn context continuity
- Configurable parameters (temperature, max tokens) for response quality tuning
- Knowledge base upload for domain-specific RAG retrieval

### Docker Deployment
- Multi-stage Dockerfile for minimal production images
- `docker-compose.yml` for one-command deployment with environment variable injection
- Volume mounts for persistent configuration and logs

### CI/CD Workflows
- GitHub Actions for automated testing on push/PR
- Matrix testing across Python versions
- Automated linting and formatting checks

## FAQ

### How do you handle different timezones?
I'm based in JST (UTC+9) and typically available during Japan business hours. However, I'm fully comfortable with asynchronous communication — I respond to messages within 24 hours and can adjust my schedule for critical milestones or meetings in US/EU timezones.

### What's your development process?
1. **Requirements Review** — Clarify scope, deliverables, and acceptance criteria
2. **Architecture & Plan** — Share a brief design document or outline before coding
3. **Implementation** — Iterative development with regular progress updates
4. **Testing** — Automated tests (unit + integration) for all core logic
5. **Delivery** — Clean code, documentation, and deployment instructions
6. **Support** — Bug fixes and minor adjustments included post-delivery

### Can you work on an existing codebase?
Absolutely. I regularly onboard onto existing projects. I start by reading tests, reviewing architecture, and understanding conventions before making changes. I follow existing code style and patterns.

### How do you handle maintenance and support?
I include a 2-week bug-fix period after delivery at no extra cost. For ongoing maintenance, I offer monthly retainer plans or per-incident support depending on the project's needs.

### What size projects do you take on?
I work on projects ranging from small scripts (a few hours) to multi-week development efforts. Minimum engagement is typically 5 hours for standalone tasks, or milestone-based for larger projects.

## Engagement Details

### Contract Types
- **Hourly**: $85/hour — Best for ongoing work, maintenance, or exploratory tasks
- **Fixed Price**: Quoted per project based on scope — Best for well-defined deliverables
- **Milestone-Based**: Payment tied to agreed milestones — Best for larger projects (2+ weeks)

### Minimum Project Size
- Minimum engagement: 5 hours (hourly) or $400 (fixed price)
- Ideal project size: 10–80 hours

### Response Time
- Initial inquiry response: Within 24 hours
- During active projects: Same-day response (within JST business hours)
- Urgent issues: Available for priority handling with advance arrangement

## Hourly Rate
$85/hour — Includes clean code, tests, documentation, and ongoing support.

## Languages
- Japanese: Native
- English: Professional working proficiency (written)
