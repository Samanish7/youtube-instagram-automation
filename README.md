# Unified YouTube + Instagram Automation Platform

**Multi-mode zero-budget pipeline** that combines the original generative engine with concepts from your other projects (hookforge clipping, yt-auto puzzles, Beyond-Viral rights review).

## Modes

| Mode | Source | What it does | Platforms |
|------|--------|--------------|-----------|
| `generate` (default) | Original youtube-instagram-automation | Stickman / kinetic / Roblox-style generative Shorts + TTS | YouTube + Instagram |
| `clip` | Inspired by hookforge | Download YouTube URL and extract simple clips (needs `yt-dlp`) | YouTube (private recommended) |
| `puzzle` | Inspired by yt-auto | Placeholder for narrated puzzle Shorts | YouTube (private) |

## Quick Start

```bash
python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# edit .env with your keys

# Original generative pipeline
python main.py --mode generate --count 3 --generate-only

# With private review (uploads as private, skips public IG)
python main.py --mode generate --count 2 --private-review

# Clip mode (requires yt-dlp + ffmpeg)
python main.py --mode clip --url "https://youtu.be/..." --count 3 --generate-only

# Puzzle stub
python main.py --mode puzzle --count 1
```

## Private Review Flag
Add `--private-review` to:
- Upload YouTube videos as **private** instead of public
- Skip Instagram public upload

This is a lightweight safety layer inspired by the Beyond-Viral rights-gated engine.

## GitHub Actions
The existing `.github/workflows/daily.yml` still runs the generate mode (generate-only by default). You can extend it later to dispatch different modes.

## Combining the Private Projects
- **hookforge** → Telegram webhook + AI scoring can be added as a FastAPI sidecar later; current clip mode is the CLI foundation.
- **yt-auto** → Full puzzle generator can replace the stub in `run_puzzle`.
- **Beyond-Viral / Beyond-Ordinary** → Rights registry, Whisper captions, editorial packets, and analytics feedback are good next modules to port into `engines/`.

## Requirements
See `requirements.txt`. For clip mode also install:
```bash
pip install yt-dlp
```

## Original Features Still Present
- Generators: stickman, roblox, kinetic, b-roll, TTS
- Uploaders: YouTube Shorts + Instagram Reels
- Daily GitHub Actions workflow
