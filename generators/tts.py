"""
Text-to-Speech with free fallbacks:
1. edge-tts (best quality)
2. gTTS (Google)
3. espeak-ng (offline)
"""

import asyncio
import subprocess
from pathlib import Path
from typing import Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import TEMP_DIR

VOICES = {
    "male": "en-US-GuyNeural",
    "female": "en-US-JennyNeural",
    "story": "en-US-ChristopherNeural",
    "fun": "en-US-AriaNeural",
}


async def _edge_tts(text: str, output_path: Path, voice: str):
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(output_path))


def _gtts(text: str, output_path: Path):
    from gtts import gTTS
    tts = gTTS(text=text, lang="en", slow=False)
    tmp = output_path.with_suffix(".tmp.mp3")
    tts.save(str(tmp))
    tmp.rename(output_path)


def _espeak(text: str, output_path: Path):
    wav_path = output_path.with_suffix(".wav")
    subprocess.run(
        ["espeak-ng", "-w", str(wav_path), "-s", "150", "-v", "en-us", text],
        check=True, capture_output=True
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-qscale:a", "4", str(output_path)],
        check=True, capture_output=True
    )
    wav_path.unlink(missing_ok=True)


def generate_voiceover(text: str, output_name: str = "voiceover", voice: str = "story") -> Path:
    output_path = TEMP_DIR / f"{output_name}.mp3"
    selected_voice = VOICES.get(voice, VOICES["story"])

    try:
        print(f"[tts] Trying edge-tts ({selected_voice})...")
        asyncio.run(_edge_tts(text, output_path, selected_voice))
        if output_path.exists() and output_path.stat().st_size > 1000:
            print(f"[tts] Saved (edge-tts) → {output_path}")
            return output_path
    except Exception as e:
        print(f"[tts] edge-tts failed: {e}")

    try:
        print("[tts] Trying gTTS...")
        _gtts(text, output_path)
        if output_path.exists() and output_path.stat().st_size > 500:
            print(f"[tts] Saved (gTTS) → {output_path}")
            return output_path
    except Exception as e:
        print(f"[tts] gTTS failed: {e}")

    try:
        print("[tts] Using espeak-ng (offline)...")
        _espeak(text, output_path)
        print(f"[tts] Saved (espeak) → {output_path}")
        return output_path
    except Exception as e:
        print(f"[tts] espeak failed: {e}")
        raise RuntimeError("All TTS methods failed") from e


def generate_scene_voiceovers(scenes: list, prefix: str = "scene") -> list:
    paths = []
    for i, scene in enumerate(scenes):
        path = generate_voiceover(scene["text"], output_name=f"{prefix}_{i}", voice="story")
        paths.append(path)
    return paths
