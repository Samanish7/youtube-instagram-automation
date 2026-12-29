"""
Improved Stickman Story Video Generator
Better poses, smoother motion, particles, dynamic movement, and background music support.
"""

import math
import random
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import (
    ImageSequenceClip, AudioFileClip, CompositeAudioClip,
    afx
)
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import TEMP_DIR, OUTPUT_DIR, RESOLUTION, FPS, DEFAULT_DURATION, ASSETS_DIR


class StickmanDrawer:
    def __init__(self, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height
        self.bg_colors = [(18, 18, 35), (22, 15, 40), (15, 25, 45), (25, 18, 38)]
        self.stick_color = (245, 245, 250)
        self.accent = (0, 210, 255)
        self.secondary = (255, 120, 50)

    def _new_frame(self, scene_idx: int = 0) -> Image.Image:
        bg = self.bg_colors[scene_idx % len(self.bg_colors)]
        return Image.new("RGB", (self.w, self.h), bg)

    def _draw_ground(self, draw: ImageDraw.ImageDraw, y_base: int):
        draw.line([(0, y_base + 120), (self.w, y_base + 120)], fill=(50, 50, 70), width=3)
        for i in range(0, self.w, 40):
            draw.line([(i, y_base + 120), (i + 15, y_base + 135)], fill=(40, 40, 60), width=2)

    def _draw_particles(self, draw: ImageDraw.ImageDraw, count: int = 20, color=(80, 80, 120)):
        for _ in range(count):
            x = random.randint(0, self.w)
            y = random.randint(0, self.h)
            r = random.randint(1, 3)
            draw.ellipse([x, y, x + r, y + r], fill=color)

    def _draw_stickman(self, draw: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0,
                       pose: str = "stand", color: Tuple = None, limb_phase: float = 0.0):
        c = color or self.stick_color
        s = scale
        head_r = int(32 * s)

        draw.ellipse([x - head_r, y - head_r * 2.6, x + head_r, y - head_r * 0.6], outline=c, width=5)
        eye_y = y - int(head_r * 1.7)
        draw.ellipse([x - 12, eye_y - 4, x - 4, eye_y + 4], fill=c)
        draw.ellipse([x + 4, eye_y - 4, x + 12, eye_y + 4], fill=c)

        body_top = y - int(head_r * 0.5)
        body_bot = y + int(75 * s)
        draw.line([(x, body_top), (x, body_bot)], fill=c, width=6)

        if pose == "stand":
            swing = math.sin(limb_phase) * 8 * s
            draw.line([(x, body_top + 18), (x - 48 * s, body_top + 55 + swing)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 48 * s, body_top + 55 - swing)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 38 * s, body_bot + 70 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 38 * s, body_bot + 70 * s)], fill=c, width=5)
        elif pose in ("run", "chase"):
            arm_swing = math.sin(limb_phase) * 55 * s
            leg_swing = math.sin(limb_phase + 0.4) * 50 * s
            draw.line([(x, body_top + 18), (x - 40 * s - arm_swing, body_top + 30)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 40 * s + arm_swing, body_top + 50)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 30 * s - leg_swing, body_bot + 65 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 25 * s + leg_swing, body_bot + 70 * s)], fill=c, width=5)
        elif pose == "fall":
            tilt = 35
            draw.line([(x, body_top), (x + tilt, body_bot)], fill=c, width=6)
            draw.line([(x + 8, body_top + 25), (x - 50, body_top + 50)], fill=c, width=5)
            draw.line([(x + 8, body_top + 25), (x + 60, body_top + 15)], fill=c, width=5)
            draw.line([(x + tilt, body_bot), (x - 25, body_bot + 45)], fill=c, width=5)
            draw.line([(x + tilt, body_bot), (x + 55, body_bot + 35)], fill=c, width=5)
        elif pose == "happy":
            draw.line([(x, body_top + 18), (x - 55 * s, body_top - 20 * s)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 55 * s, body_top - 20 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 32 * s, body_bot + 72 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 32 * s, body_bot + 72 * s)], fill=c, width=5)
            draw.arc([x - 16, y - 38, x + 16, y - 12], 10, 170, fill=c, width=4)
        elif pose == "look":
            draw.line([(x, body_top + 18), (x - 35 * s, body_top + 50)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 65 * s, body_top + 5)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 28 * s, body_bot + 70 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 38 * s, body_bot + 70 * s)], fill=c, width=5)
        elif pose == "fly":
            draw.line([(x, body_top + 18), (x - 70 * s, body_top - 25)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 70 * s, body_top - 25)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 18 * s, body_bot + 45 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 18 * s, body_bot + 45 * s)], fill=c, width=5)
        elif pose == "build":
            draw.line([(x, body_top + 18), (x - 45 * s, body_top + 40)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 50 * s, body_top + 15)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 30 * s, body_bot + 70 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 30 * s, body_bot + 70 * s)], fill=c, width=5)
        elif pose == "sad":
            draw.line([(x, body_top + 18), (x - 40 * s, body_top + 65)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 40 * s, body_top + 65)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 25 * s, body_bot + 65 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 25 * s, body_bot + 65 * s)], fill=c, width=5)
            draw.arc([x - 12, y - 20, x + 12, y - 5], 200, 340, fill=c, width=3)
        else:
            draw.line([(x, body_top + 18), (x - 48 * s, body_top + 55)], fill=c, width=5)
            draw.line([(x, body_top + 18), (x + 48 * s, body_top + 55)], fill=c, width=5)
            draw.line([(x, body_bot), (x - 38 * s, body_bot + 70 * s)], fill=c, width=5)
            draw.line([(x, body_bot), (x + 38 * s, body_bot + 70 * s)], fill=c, width=5)

    def _draw_text(self, draw: ImageDraw.ImageDraw, text: str, y_pos: int = 160):
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
        except Exception:
            font = ImageFont.load_default()
        words = text.split()
        lines = []
        current = ""
        for w in words:
            test = current + " " + w if current else w
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] < self.w - 100:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
        if current:
            lines.append(current)
        for i, line in enumerate(lines[:4]):
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            x = (self.w - tw) // 2
            draw.text((x + 3, y_pos + i * 56 + 3), line, font=font, fill=(0, 0, 0))
            draw.text((x, y_pos + i * 56), line, font=font, fill=(255, 255, 255))

    def create_scene_frames(self, scene: Dict, num_frames: int = 48, scene_idx: int = 0) -> List[Image.Image]:
        frames = []
        action = scene.get("action", "stand")
        text = scene.get("text", "")
        for i in range(num_frames):
            img = self._new_frame(scene_idx)
            draw = ImageDraw.Draw(img)
            self._draw_particles(draw, count=18, color=(70, 70, 110))
            progress = i / max(num_frames - 1, 1)
            phase = progress * math.pi * 6
            base_x = self.w // 2
            base_y = self.h // 2 + 80
            self._draw_ground(draw, base_y)
            if action in ("run", "chase"):
                offset = int(math.sin(progress * math.pi * 3) * 110)
                self._draw_stickman(draw, base_x + offset, base_y, pose="run", limb_phase=phase)
                if action == "chase":
                    self._draw_stickman(draw, base_x + offset - 200, base_y, pose="run", color=self.secondary, limb_phase=phase + 1.2)
            elif action == "fall":
                fall_y = base_y + int(progress * 220)
                self._draw_stickman(draw, base_x, fall_y, pose="fall", limb_phase=phase)
            elif action == "fly":
                fly_y = base_y - int(math.sin(progress * math.pi) * 180)
                self._draw_stickman(draw, base_x, fly_y, pose="fly", limb_phase=phase)
            elif action == "happy":
                bounce = int(abs(math.sin(progress * math.pi * 4)) * 35)
                self._draw_stickman(draw, base_x, base_y - bounce, pose="happy", limb_phase=phase)
            elif action == "build":
                self._draw_stickman(draw, base_x, base_y, pose="build", limb_phase=phase)
                bx = base_x + 70
                by = base_y + 20 - int(progress * 40)
                draw.rectangle([bx, by, bx + 40, by + 40], outline=self.accent, width=3)
            else:
                self._draw_stickman(draw, base_x, base_y, pose=action, limb_phase=phase)
            self._draw_text(draw, text, y_pos=150)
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


def generate_stickman_video(story: Dict, audio_path: Path, output_name: str) -> Path:
    print(f"[stickman] Creating improved video for: {story['title']}")
    drawer = StickmanDrawer(*RESOLUTION)
    all_frames = []
    scenes = story["scenes"]
    frames_per_scene = max(40, int((DEFAULT_DURATION * FPS) / max(len(scenes), 1)))
    for idx, scene in enumerate(scenes):
        frames = drawer.create_scene_frames(scene, num_frames=frames_per_scene, scene_idx=idx)
        all_frames.extend(frames)
    np_frames = [np.array(f) for f in all_frames]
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
            music = AudioFileClip(str(music_path)).volumex(0.18)
            if music.duration < clip.duration:
                music = afx.audio_loop(music, duration=clip.duration)
            else:
                music = music.subclip(0, clip.duration)
            final_audio = CompositeAudioClip([voice, music])
            print(f"[stickman] Added background music: {music_path.name}")
        except Exception as e:
            print(f"[stickman] Music mix failed ({e}), using voice only")
    final = clip.set_audio(final_audio) if final_audio else clip
    output_path = OUTPUT_DIR / f"{output_name}.mp4"
    final.write_videofile(str(output_path), fps=FPS, codec="libx264", audio_codec="aac", preset="medium", threads=4, logger=None)
    print(f"[stickman] Video saved → {output_path}")
    return output_path
