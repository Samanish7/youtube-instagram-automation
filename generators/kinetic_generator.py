"""
Kinetic Typography / Text-on-screen video generator.
Improved with better timing, colors, and background music support.
"""

import random
from pathlib import Path
from typing import Dict, List, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import ImageSequenceClip, AudioFileClip, CompositeAudioClip, afx
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import OUTPUT_DIR, RESOLUTION, FPS, DEFAULT_DURATION, ASSETS_DIR


def create_kinetic_frames(story: Dict, num_frames_per_scene: int = 60) -> List:
    w, h = RESOLUTION
    frames = []
    bg_colors = [(12, 12, 22), (18, 10, 28), (10, 18, 32), (20, 12, 25), (8, 15, 28)]

    for idx, scene in enumerate(story["scenes"]):
        text = scene["text"]
        bg = bg_colors[idx % len(bg_colors)]

        for i in range(num_frames_per_scene):
            img = Image.new("RGB", (w, h), bg)
            draw = ImageDraw.Draw(img)

            try:
                font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
                font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)
            except Exception:
                font_large = ImageFont.load_default()
                font_small = font_large

            progress = i / max(num_frames_per_scene - 1, 1)

            words = text.split()
            lines = []
            current = ""
            for word in words:
                test = (current + " " + word).strip()
                bbox = draw.textbbox((0, 0), test, font=font_large)
                if bbox[2] < w - 120:
                    current = test
                else:
                    if current:
                        lines.append(current)
                    current = word
            if current:
                lines.append(current)

            total_h = len(lines) * 75
            start_y = (h - total_h) // 2

            for li, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font_large)
                tw = bbox[2] - bbox[0]
                x = (w - tw) // 2
                y = start_y + li * 75
                draw.text((x + 4, y + 4), line, font=font_large, fill=(0, 0, 0))
                draw.text((x, y), line, font=font_large, fill=(255, 255, 255))

            title = story.get("title", "")
            bbox = draw.textbbox((0, 0), title, font=font_small)
            draw.text(((w - (bbox[2] - bbox[0])) // 2, 110), title, font=font_small, fill=(160, 170, 255))

            bar_w = int(progress * (w - 100))
            draw.rectangle([50, h - 40, 50 + bar_w, h - 28], fill=(80, 120, 255))

            frames.append(img)
    return frames


def _find_background_music() -> Optional[Path]:
    music_dir = ASSETS_DIR / "music"
    if not music_dir.exists():
        return None
    for ext in ("*.mp3", "*.wav", "*.m4a", "*.ogg"):
        files = list(music_dir.glob(ext))
        if files:
            return random.choice(files)
    return None


def generate_kinetic_video(story: Dict, audio_path: Path, output_name: str) -> Path:
    print(f"[kinetic] Creating video for: {story['title']}")
    frames_per_scene = max(48, int((DEFAULT_DURATION * FPS) / max(len(story["scenes"]), 1)))
    frames = create_kinetic_frames(story, frames_per_scene)
    np_frames = [np.array(f) for f in frames]
    clip = ImageSequenceClip(np_frames, fps=FPS)

    voice = None
    if audio_path and Path(audio_path).exists():
        voice = AudioFileClip(str(audio_path))
        if voice.duration > clip.duration:
            voice = voice.subclip(0, clip.duration)
        else:
            clip = clip.set_duration(voice.duration)

    music_path = _find_background_music()
    final_audio = voice
    if music_path and voice:
        try:
            music = AudioFileClip(str(music_path)).volumex(0.15)
            if music.duration < clip.duration:
                music = afx.audio_loop(music, duration=clip.duration)
            else:
                music = music.subclip(0, clip.duration)
            final_audio = CompositeAudioClip([voice, music])
            print(f"[kinetic] Added background music: {music_path.name}")
        except Exception as e:
            print(f"[kinetic] Music mix failed ({e}), using voice only")

    final = clip.set_audio(final_audio) if final_audio else clip

    output_path = OUTPUT_DIR / f"{output_name}.mp4"
    final.write_videofile(
        str(output_path), fps=FPS, codec="libx264", audio_codec="aac",
        preset="medium", threads=4, logger=None
    )
    print(f"[kinetic] Video saved → {output_path}")
    return output_path
