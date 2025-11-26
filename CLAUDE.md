# CLAUDE.md - AI Assistant Guide

## Repository Overview

This is a **Telegram Bot** project written in Python that fetches articles from websites, rewrites them using OpenAI's API, and delivers the rewritten content through Telegram commands.

**Current State**: Single-file implementation with core functionality operational.

---

## Codebase Structure

```
my_telegram_bot/
├── my_telegram_bot.py    # Main bot implementation (58 lines)
└── CLAUDE.md            # This file
```

### File: `my_telegram_bot.py`

**Purpose**: Complete Telegram bot implementation with web scraping and AI rewriting capabilities.

**Key Components**:

1. **Web Scraping** (`fetch_article`, lines 16-25)
   - Uses `requests` + `BeautifulSoup` to extract article content
   - Targets `<article>` HTML tags
   - Basic error handling with try/except

2. **AI Rewriting** (`rewrite_article`, lines 27-38)
   - Uses OpenAI's legacy `text-davinci-003` model
   - Completions API (older style, not Chat API)
   - 500 token limit, temperature 0.7

3. **Telegram Handler** (`send_rewritten_article`, lines 40-45)
   - Async function using python-telegram-bot library
   - Responds to `/send_article` command
   - Hardcoded URL: `https://colorflowers.ru/a-vy-uzhe-gotovy-k-8-marta/`

4. **Main Entry** (`main`, lines 47-54)
   - Initializes Telegram bot with token from environment
   - Sets up polling for messages
   - Registers command handler

---

## Dependencies

Based on imports, this project requires:

```python
# External packages (need to be in requirements.txt)
requests          # HTTP requests for web scraping
beautifulsoup4    # HTML parsing
openai            # OpenAI API client
python-telegram-bot  # Telegram Bot API wrapper
```

**Note**: There is NO `requirements.txt` file currently. Consider creating one.

---

## Environment Variables

The bot requires these environment variables to function:

| Variable | Purpose | Required | Used In |
|----------|---------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | ✅ Yes | Line 13 |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token | ✅ Yes | Line 48 |

**Setup Instructions**:
```bash
export OPENAI_API_KEY="sk-..."
export TELEGRAM_BOT_TOKEN="123456:ABC-DEF..."
python my_telegram_bot.py
```

---

## Development Workflow

### Current Git Branch Strategy

- **Active Branch**: `claude/claude-md-mifmzcr4tawn663m-01JWf7NYrgaHNV4FPTTpsoQm`
- All Claude-initiated changes should be committed to branches starting with `claude/`
- Main branch exists but is not currently checked out

### Commit Patterns

Historical commits show:
- Simple commit messages: "Update my_telegram_bot.py"
- Frequent small iterations
- Direct commits without PRs (single-file project)

**Recommendations for AI Assistants**:
- Use descriptive commit messages explaining WHAT changed (e.g., "Add error handling to fetch_article")
- Commit logical units of work
- Always push to `claude/*` branches

---

## Code Conventions

### Language
- **Primary Language**: Russian (comments, prompts, error messages)
- Variable names and function names are in English

### Style
- **Logging**: Configured at module level (line 10)
  - Format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
  - Level: INFO
  - Use `logging.error()` for exceptions

- **Error Handling**: Try/except blocks with logged errors
- **Async/Await**: Required for Telegram handlers
- **Type Hints**: Not currently used (but could be added)

---

## Known Issues & Technical Debt

### 1. **Deprecated OpenAI API Usage**
**Location**: `my_telegram_bot.py:29-35`

The code uses the legacy Completions API with `text-davinci-003`:
```python
response = client.completions.create(
    model="text-davinci-003",  # DEPRECATED MODEL
    prompt="Переформулируйте следующий текст: " + article_text,
    ...
)
```

**Problem**:
- `text-davinci-003` was shut down by OpenAI on January 4, 2024
- This code will fail with API errors

**Solution**: Migrate to Chat Completions API:
```python
response = client.chat.completions.create(
    model="gpt-3.5-turbo",  # or "gpt-4"
    messages=[
        {"role": "system", "content": "You are a helpful assistant that rewrites articles."},
        {"role": "user", "content": f"Переформулируйте следующий текст: {article_text}"}
    ],
    max_tokens=500,
    temperature=0.7
)
return response.choices[0].message.content.strip()
```

### 2. **Hardcoded URL**
**Location**: `my_telegram_bot.py:41`

The article URL is hardcoded in the handler:
```python
url = 'https://colorflowers.ru/a-vy-uzhe-gotovy-k-8-marta/'
```

**Problem**: Can only fetch one specific article

**Solution**: Accept URL as command argument:
```python
async def send_rewritten_article(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: /send_article <URL>")
        return
    url = context.args[0]
    ...
```

### 3. **Missing Requirements File**
No `requirements.txt` or `pyproject.toml` for dependency management.

### 4. **No Tests**
No test files or testing framework configured.

### 5. **Limited Article Extraction**
Only looks for `<article>` tags - may miss content in different HTML structures.

---

## AI Assistant Guidelines

### When Making Changes

1. **Always Read First**: Use `Read` tool on `my_telegram_bot.py` before suggesting changes
2. **Test Locally First**: Run the bot with test credentials before pushing
3. **Check API Compatibility**: Verify OpenAI/Telegram API versions match the code
4. **Preserve Russian Text**: Keep error messages and prompts in Russian
5. **Add Logging**: Use `logging.info()` or `logging.error()` for important events

### When Adding Features

1. **Keep It Simple**: This is a single-file project - don't over-engineer
2. **Environment Variables**: Use `os.getenv()` for any configuration
3. **Error Handling**: Always wrap external API calls in try/except
4. **Async Functions**: Telegram handlers MUST be async
5. **Type Hints**: Consider adding them for clarity (not currently present)

### When Fixing Bugs

1. **Priority Order**:
   - Fix the OpenAI API deprecation first (blocks functionality)
   - Add requirements.txt (helps deployment)
   - Make URL configurable (improves usability)
   - Add error messages for users (improves UX)

2. **Preserve Functionality**: Don't break existing `/send_article` command

### Git Workflow

```bash
# Development branch pattern
git checkout -b claude/descriptive-feature-name-{session-id}

# Commit with descriptive messages
git add my_telegram_bot.py
git commit -m "Fix: Migrate from text-davinci-003 to gpt-3.5-turbo"

# Push with upstream tracking
git push -u origin claude/branch-name
```

**Important**: Branch names MUST start with `claude/` and end with session ID for push authentication.

---

## Quick Reference Commands

### Running the Bot
```bash
# Set environment variables
export OPENAI_API_KEY="your-key"
export TELEGRAM_BOT_TOKEN="your-token"

# Run bot
python my_telegram_bot.py
```

### Testing Bot Commands
Once running, in Telegram:
```
/send_article
```

### Checking Logs
Logs output to console (stdout) with timestamps and levels.

---

## Related Documentation

- [python-telegram-bot docs](https://docs.python-telegram-bot.org/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)
- [BeautifulSoup docs](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Telegram Bot API](https://core.telegram.org/bots/api)

---

## Last Updated

**Date**: 2025-11-26
**Commit**: 07d625e
**Branch**: claude/claude-md-mifmzcr4tawn663m-01JWf7NYrgaHNV4FPTTpsoQm

---

## Summary for AI Assistants

This is a **simple, single-file Telegram bot** that:
- ✅ Fetches web articles via BeautifulSoup
- ⚠️ Uses **DEPRECATED** OpenAI API (needs immediate fix)
- ✅ Sends rewritten content to Telegram users
- ❌ Has hardcoded URL (should be parameterized)
- ❌ Missing requirements.txt
- ❌ No tests

**First Priority**: Fix OpenAI API deprecation or the bot won't work at all.
