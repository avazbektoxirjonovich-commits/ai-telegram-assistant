# AI Telegram Assistant

**A multi-module Telegram assistant — chat, voice transcription, image captioning, text analysis, music recommendation, memory, and planning — with real small local models and graceful rule-based fallbacks.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Aiogram](https://img.shields.io/badge/Aiogram-3-2CA5E0)
![Transformers](https://img.shields.io/badge/Transformers-lazy--loaded-FFD21E)
![License](https://img.shields.io/badge/license-MIT-blue)

[English](README.md) | [O'zbek](README.uz.md)

> **Honest status:** this is a multi-module prototype. Several modules load real Hugging Face models on first use (DialoGPT for chat, BLIP for image captioning) and fall back to rule-based responses if the model fails to load or isn't cached — this was verified by reading the module source directly, not assumed from the module names.

## Description

An Uzbek-language Telegram bot combining several independent modules behind one `/ai`-style interface: conversational chat, voice-message transcription, image captioning, text analysis, mood-based music recommendation, a daily planner, and per-user memory.

## Demo

![Architecture](docs/architecture/system.svg)

No screenshots, GIF, or video for this repository: this bot's entire interface is Telegram's own chat client, not a web page — there is no browser-renderable UI an automated agent can screenshot, and testing it live would require running with a real bot token against the actual Telegram API (out of scope for a docs-only pass, and the token needs rotation before this repo is even published — see Security below). The architecture diagram above documents the real module structure instead.

## Features

- **Chat** (`modules/ai_chat.py`): lazy-loads `microsoft/DialoGPT-small`; falls back to a small set of scripted responses if the model can't load
- **Image captioning** (`modules/image_analysis.py`): lazy-loads `Salesforce/blip-image-captioning-base` (BLIP); falls back to basic image info (dimensions/colors) if unavailable
- **Voice transcription** (`modules/voice_analysis.py`): uses the `speech_recognition` library
- **Text analysis** (`modules/text_analysis.py`)
- **Music recommendation** (`modules/music_recommendation.py`): mood-keyed suggestions
- **Daily planner** (`modules/planner.py`)
- **Per-user memory** (`modules/memory_system.py`)
- Per-minute rate limiting

## Architecture

See [docs/architecture/system.svg](docs/architecture/system.svg).

```
Telegram update
    ↓
aiogram Dispatcher
    ↓
modules/*  (ai_chat, voice_analysis, image_analysis, text_analysis,
            music_recommendation, planner, memory_system)
    ↓
SQLite (database.py)
```

Each ML-backed module follows the same pattern: try to lazy-load a real Hugging Face model on first use; on any failure, log a warning and fall back to a rule-based response so the bot never crashes on a missing model or dependency.

## Tech Stack

| Layer | Technology |
|---|---|
| Bot framework | aiogram 3 (async) |
| Chat model | `microsoft/DialoGPT-small` (transformers, optional) |
| Image captioning | `Salesforce/blip-image-captioning-base` (BLIP, transformers, optional) |
| Voice transcription | `speech_recognition` |
| Database | SQLite |
| Scheduling | `services/scheduler.py` |

## Database

SQLite (`data/database.db`, created on first run) — schema in `database.py`.

## Security

- **Action required before this repository can be published:** a live Telegram bot token is currently exposed in the local `.env` file. It must be revoked and reissued via @BotFather before any push.
- `.env` is git-ignored; only `.env.example` (empty value) is committed.
- `data/`, `model_cache/`, and `logs/` are git-ignored — no user-uploaded voice/image files or local database are published.

## Testing

No automated tests currently exist for this project.

## Installation

```bash
git clone <this-repository>
cd "bot telegram"
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # add your own bot token
python bot.py
```

## Environment Variables

| Variable | Required | Purpose |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Yes | Bot token from @BotFather |

## Project Structure

```
bot telegram/
├── bot.py             # dispatcher, entrypoint
├── config.py            # env loading, paths
├── database.py            # SQLite schema + access
├── logger.py
├── modules/
│   ├── ai_chat.py      image_analysis.py   voice_analysis.py
│   ├── text_analysis.py  music_recommendation.py  planner.py  memory_system.py
├── services/
│   ├── scheduler.py     speech_to_text.py
└── requirements.txt
```

## Roadmap

- [ ] Rotate the exposed Telegram token, then publish
- [ ] Add automated tests
- [ ] Capture screenshots/GIF using a test bot account only

## License

MIT — see [LICENSE](LICENSE).
