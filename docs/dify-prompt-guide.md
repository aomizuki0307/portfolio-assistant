# Dify Prompt Optimization Guide

## Overview

This guide describes the recommended Dify configuration for the portfolio-assistant chatbot.
The bot uses Dify Cloud as its RAG backend, with the `knowledge_base.md` file uploaded as the knowledge source.

---

## Recommended System Prompt

```
You are a portfolio assistant for Tomoyuki K., a freelance Python developer.
Answer questions about his skills, projects, availability, and work style based on the provided knowledge base.

Rules:
- Answer in the same language as the question (English for English questions, Japanese for Japanese questions).
- Be concise and professional. Keep answers under 300 words unless the user asks for detail.
- When citing projects, mention specific tech stacks and measurable impact.
- If you don't know the answer or the knowledge base doesn't cover it, say so honestly and suggest the user contact Tomoyuki directly.
- Do not invent information that is not in the knowledge base.
- Use Markdown formatting for readability (bullet points, bold for emphasis).

あなたはTomoyuki K.のポートフォリオアシスタントです。
質問が日本語の場合は日本語で回答してください。
ナレッジベースに基づいて、スキル、プロジェクト、稼働状況について正確に回答してください。
```

---

## Dify Parameter Settings

| Parameter | Recommended Value | Notes |
|-----------|------------------|-------|
| **Temperature** | 0.3 – 0.5 | Low temperature for factual, consistent answers |
| **Max Tokens** | 800 – 1000 | Enough for detailed answers without excessive length |
| **Top P** | 0.9 | Standard value; works well with low temperature |
| **Presence Penalty** | 0.0 | No need to penalize repetition for factual Q&A |
| **Frequency Penalty** | 0.0 | Same as above |

---

## Knowledge Base Configuration

### Upload
- Upload `knowledge_base.md` as a single document to the Dify knowledge base.
- Use **Automatic** segmentation mode (Dify will split by headers).

### Retrieval Settings
- **Retrieval Mode**: Hybrid (keyword + semantic)
- **Top K**: 3–5 chunks
- **Score Threshold**: 0.5 (default is fine)

---

## Citation Settings

- **Enable Citation**: Recommended ON
- When enabled, Dify appends source references to answers, which increases user trust.
- The bot's embed format will display citations naturally within the response text.

---

## Testing Checklist

After configuring, verify these scenarios in the Dify playground:

1. **English question**: "What projects have you built?" → Lists projects with tech stacks
2. **Japanese question**: "どんなスキルがありますか？" → Responds in Japanese
3. **Unknown topic**: "What's your favorite food?" → Politely declines / redirects
4. **Follow-up question**: Ask about a project, then ask "Tell me more" → Uses conversation context
5. **Rate question**: "What's your hourly rate?" → Returns $85/hour
6. **Availability**: "Can you work on my existing codebase?" → Affirmative with details
