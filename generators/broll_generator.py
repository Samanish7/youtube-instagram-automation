"""
Stock-footage shorts: Pixabay video backgrounds, voiceover, captions, optional music.
"""

import random
import re
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

from generators.mp_compat import (
    AudioFileClip,
    CompositeAudioClip,
    ImageSequenceClip,
    cut,
    loop_audio,
    volume,
    with_audio,
    with_duration,
)
from config import ASSETS_DIR, FPS, OUTPUT_DIR, PIXABAY_API_KEY, RESOLUTION, TEMP_DIR

STOP = {
    "the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with", "you",
    "your", "is", "was", "it", "this", "that", "just", "from", "will", "are",
}


def _query_for(text: str) -> str:
    words = [w for w in re.findall(r"[a-zA-Z]{4,}", text.lower()) if w not in STOP]
    if not words:
        return random.choice(["cinematic nature", "city night", "ocean waves", "forest"])
    return " ".join(words[:3])


def _search_videos(query: str) -> List[str]:
    if not PIXABAY_API_KEY:
        raise RuntimeError("PIXABAY_API_KEY is missing from the .env file")
    url = "https://pixabay.com/api/videos/"
    r = requests.get(url, params={
        "key": PIXABAY_API_KEY,
        "q": query,
        "per_page": 8,
        "safesearch": "true",
    }, timeout=30)
    r.raise_for_status()
    hits = r.json().get("hits") or []
    urls = []
    for hit in hits:
        videos = hit.get("videos") or {}
        for size in ("medium", "small", "tiny", "large"):
            link = (videos.get(size) or {}).get("url")
            if link:
                urls.append(link)
                break
    return urls


def _download(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1024 * 256):
                if chunk:
                    f.write(chunk)
    return dest


def _load_clip(path: Path):
    try:
        from moviepy import VideoFileClip
    except ImportError:
        from moviepy.editor import VideoFileClip
    return VideoFileClip(str(path))


def _cover_vertical(clip):
    w, h = RESOLUTION
    scale = max(w / clip.w, h / clip.h)
    if hasattr(clip, "resized"):
        clip = clip.resized(scale)
        return clip.cropped(x_center=clip.w / 2, y_center=clip.h / 2, width=w, height=h)
    clip = clip.resize(scale)
    return clip.crop(x_center=clip.w / 2, y_center=clip.h / 2, width=w, height=h)


def _concat(clips):
    try:
        from moviepy import concatenate_videoclips
    except ImportError:
        from moviepy.editor import concatenate_videoclips
    return concatenate_videoclips(clips, method="compose")


def _font(size):
    for name in ("arial.ttf", "Arial.ttf", "C:\\Windows\\Fonts\\arial.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _caption_frame(text: str):
    w, h = RESOLUTION
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _font(64)
    words = text.split()
    lines, cur = [], ""
    for word in words:
        test = (cur + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] < w - 140:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    line_h = 78
    block_h = len(lines) * line_h + 40
    top = h - 280 - block_h
    draw.rounded_rectangle([70, top, w - 70, top + block_h], radius=24, fill=(0, 0, 0, 170))
    y = top + 20
    for line in lines:
        tw = draw.textbbox((0, 0), line, font=font)[2]
        draw.text(((w - tw) / 2, y), line, font=font, fill=(255, 255, 255, 255))
        y += line_h
    return np.array(img)


def _find_music() -> Optional[Path]:
    music_dir = ASSETS_DIR / "music"
    if not music_dir.exists():
        return None
    files = []
    for ext in ("*.mp3", "*.wav", "*.m4a", "*.ogg"):
        files.extend(music_dir.glob(ext))
    return random.choice(files) if files else None


def generate_broll_video(story: Dict, audio_path: Path, output_name: str) -> Path:
    print(f"[broll] Creating stock-footage video for: {story['title']}")
    voice = AudioFileClip(str(audio_path))
    scenes = story["scenes"]
    each = max(2.5, voice.duration / max(len(scenes), 1))

    raw_clips = []
    used = set()
    for i, scene in enumerate(scenes):
        query = _query_for(scene["text"])
        print(f"[broll] Clip {i+1}: {query}")
        urls = _search_videos(query) or _search_videos("cinematic")
        url = next((u for u in urls if u not in used), urls[0])
        used.add(url)
        path = _download(url, TEMP_DIR / f"{output_name}_{i}.mp4")
        clip = _cover_vertical(_load_clip(path)).without_audio()
        if clip.duration < each:
            clip = _concat([clip] * (int(each / clip.duration) + 1))
        raw_clips.append(cut(clip, each))

    video = _concat(raw_clips)
    if video.duration > voice.duration:
        video = cut(video, voice.duration)
    else:
        voice = cut(voice, video.duration)

    n = max(1, int(video.duration * FPS))
    scene_frames = max(1, n // max(len(scenes), 1))
    captions = [_caption_frame(s["text"]) for s in scenes]
    frames = []
    for i, frame in enumerate(video.iter_frames(fps=FPS, dtype="uint8")):
        base = Image.fromarray(frame).convert("RGBA")
        cap = Image.fromarray(captions[min(i // scene_frames, len(captions) - 1)])
        frames.append(np.array(Image.alpha_composite(base, cap).convert("RGB")))
    video.close()
    for c in raw_clips:
        try:
            c.close()
        except Exception:
            pass

    clip = ImageSequenceClip(frames, fps=FPS)
    if abs(clip.duration - voice.duration) > 0.4:
        if voice.duration > clip.duration:
            voice = cut(voice, clip.duration)
        else:
            clip = with_duration(clip, voice.duration)

    final_audio = voice
    music_path = _find_music()
    if music_path:
        try:
            music = volume(AudioFileClip(str(music_path)), 0.12)
            music = loop_audio(music, clip.duration) if music.duration < clip.duration else cut(music, clip.duration)
            final_audio = CompositeAudioClip([voice, music])
            print(f"[broll] Music: {music_path.name}")
        except Exception as e:
            print(f"[broll] Music skipped ({e})")

    final = with_audio(clip, final_audio)
    output_path = OUTPUT_DIR / f"{output_name}.mp4"
    final.write_videofile(
        str(output_path), fps=FPS, codec="libx264", audio_codec="aac",
        preset="veryfast", threads=2, logger=None,
    )
    print(f"[broll] Video saved -> {output_path}")
    return output_path
