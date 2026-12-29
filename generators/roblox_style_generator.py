"""
Improved Roblox-style story video generator.
Better blocky characters, more poses, simple environments, background music support.
"""

import math
import random
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import ImageSequenceClip, AudioFileClip, CompositeAudioClip, afx
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import TEMP_DIR, OUTPUT_DIR, RESOLUTION, FPS, DEFAULT_DURATION, ASSETS_DIR


class RobloxDrawer:
    def __init__(self, width=1080, height=1920):
        self.w = width
        self.h = height
        self.bg_colors = [(25, 35, 65), (30, 40, 70), (20, 30, 55), (35, 25, 60)]
        self.colors = [(0, 162, 255), (255, 85, 0), (0, 255, 127), (255, 0, 127), (255, 215, 0), (180, 80, 255)]

    def _new_frame(self, scene_idx=0):
        return Image.new("RGB", (self.w, self.h), self.bg_colors[scene_idx % len(self.bg_colors)])

    def _draw_grid(self, draw):
        for gx in range(0, self.w, 70):
            draw.line([(gx, 0), (gx, self.h)], fill=(45, 55, 90), width=1)
        for gy in range(0, self.h, 70):
            draw.line([(0, gy), (self.w, gy)], fill=(45, 55, 90), width=1)

    def _draw_blocky_character(self, draw, x, y, color, pose="stand", scale=1.0, phase=0.0):
        s = scale
        head_size = int(48 * s)
        draw.rectangle([x - head_size//2, y - head_size*2.1, x + head_size//2, y - head_size*0.9], fill=color, outline=(15, 15, 15), width=3)
        draw.rectangle([x - 14, y - head_size*1.75, x - 4, y - head_size*1.35], fill=(255, 255, 255))
        draw.rectangle([x + 4, y - head_size*1.75, x + 14, y - head_size*1.35], fill=(255, 255, 255))
        draw.rectangle([x - 11, y - head_size*1.65, x - 7, y - head_size*1.45], fill=(20, 20, 20))
        draw.rectangle([x + 7, y - head_size*1.65, x + 11, y - head_size*1.45], fill=(20, 20, 20))
        body_h = int(65 * s)
        draw.rectangle([x - 28*s, y - head_size*0.9, x + 28*s, y - head_size*0.9 + body_h], fill=color, outline=(15, 15, 15), width=3)
        swing = math.sin(phase) * 12 * s
        if pose in ("stand", "look", "happy", "win", "spawn"):
            draw.rectangle([x - 52*s, y - head_size*0.7 + swing, x - 28*s, y - head_size*0.7 + 45*s], fill=color)
            draw.rectangle([x + 28*s, y - head_size*0.7 - swing, x + 52*s, y - head_size*0.7 + 45*s], fill=color)
            draw.rectangle([x - 26*s, y - head_size*0.9 + body_h, x - 6*s, y - head_size*0.9 + body_h + 55*s], fill=color)
            draw.rectangle([x + 6*s, y - head_size*0.9 + body_h, x + 26*s, y - head_size*0.9 + body_h + 55*s], fill=color)
        elif pose in ("run", "chase"):
            arm_s = math.sin(phase) * 20 * s
            leg_s = math.sin(phase + 0.5) * 18 * s
            draw.rectangle([x - 55*s - arm_s, y - head_size*0.9, x - 28*s, y - head_size*0.5 + 30*s], fill=color)
            draw.rectangle([x + 28*s, y - head_size*0.6 + arm_s, x + 55*s, y - head_size*0.2 + 40*s], fill=color)
            draw.rectangle([x - 28*s - leg_s, y - head_size*0.9 + body_h, x - 5*s, y - head_size*0.9 + body_h + 50*s], fill=color)
            draw.rectangle([x + 5*s + leg_s, y - head_size*0.9 + body_h, x + 28*s, y - head_size*0.9 + body_h + 55*s], fill=color)
        elif pose == "jump":
            draw.rectangle([x - 50*s, y - head_size*1.1, x - 28*s, y - head_size*0.5], fill=color)
            draw.rectangle([x + 28*s, y - head_size*1.1, x + 50*s, y - head_size*0.5], fill=color)
            draw.rectangle([x - 22*s, y - head_size*0.9 + body_h, x - 4*s, y - head_size*0.9 + body_h + 35*s], fill=color)
            draw.rectangle([x + 4*s, y - head_size*0.9 + body_h, x + 22*s, y - head_size*0.9 + body_h + 35*s], fill=color)
        elif pose == "fall":
            draw.rectangle([x - 40*s, y - head_size*0.5, x - 15*s, y + 20], fill=color)
            draw.rectangle([x + 15*s, y - head_size*0.5, x + 40*s, y + 20], fill=color)
            draw.rectangle([x - 20*s, y + 30, x + 5*s, y + 80], fill=color)
            draw.rectangle([x + 10*s, y + 25, x + 35*s, y + 70], fill=color)
        else:
            draw.rectangle([x - 50*s, y - head_size*0.7, x - 28*s, y - head_size*0.7 + 45*s], fill=color)
            draw.rectangle([x + 28*s, y - head_size*0.7, x + 50*s, y - head_size*0.7 + 45*s], fill=color)
            draw.rectangle([x - 26*s, y - head_size*0.9 + body_h, x - 6*s, y - head_size*0.9 + body_h + 55*s], fill=color)
            draw.rectangle([x + 6*s, y - head_size*0.9 + body_h, x + 26*s, y - head_size*0.9 + body_h + 55*s], fill=color)

    def _draw_text(self, draw, text, y=150):
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        except Exception:
            font = ImageFont.load_default()
        words = text.split()
        lines = []
        current = ""
        for w in words:
            test = (current + " " + w).strip()
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] < self.w - 90:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
        if current:
            lines.append(current)
        for i, line in enumerate(lines[:4]):
            bbox = draw.textbbox((0, 0), line, font=font)
            x = (self.w - (bbox[2] - bbox[0])) // 2
            draw.text((x + 2, y + i * 54 + 2), line, font=font, fill=(0, 0, 0))
            draw.text((x, y + i * 54), line, font=font, fill=(255, 255, 255))

    def create_scene_frames(self, scene: Dict, num_frames: int = 48, scene_idx: int = 0) -> List[Image.Image]:
        frames = []
        action = scene.get("action", "stand")
        text = scene.get("text", "")
        color = random.choice(self.colors)
        for i in range(num_frames):
            img = self._new_frame(scene_idx)
            draw = ImageDraw.Draw(img)
            self._draw_grid(draw)
            progress = i / max(num_frames - 1, 1)
            phase = progress * math.pi * 5
            cx, cy = self.w // 2, self.h // 2 + 60
            if action in ("run", "chase"):
                offset = int(math.sin(progress * math.pi * 3) * 100)
                self._draw_blocky_character(draw, cx + offset, cy, color, pose="run", phase=phase)
                if action == "chase":
                    self._draw_blocky_character(draw, cx + offset - 190, cy, (255, 100, 50), pose="run", phase=phase + 1)
            elif action == "jump":
                jump = int(abs(math.sin(progress * math.pi * 2)) * 130)
                self._draw_blocky_character(draw, cx, cy - jump, color, pose="jump", phase=phase)
            elif action == "fall":
                fall = int(progress * 240)
                self._draw_blocky_character(draw, cx, cy + fall, color, pose="fall", phase=phase)
            elif action in ("happy", "win"):
                bounce = int(abs(math.sin(progress * 4)) * 35)
                self._draw_blocky_character(draw, cx, cy - bounce, color, pose="happy", phase=phase)
            elif action == "fly":
                fly = int(math.sin(progress * math.pi) * 150)
                self._draw_blocky_character(draw, cx, cy - fly, color, pose="jump", phase=phase)
            else:
                self._draw_blocky_character(draw, cx, cy, color, pose=action, phase=phase)
            self._draw_text(draw, text)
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


def generate_roblox_video(story: Dict, audio_path: Path, output_name: str) -> Path:
    print(f"[roblox] Creating improved video for: {story['title']}")
    drawer = RobloxDrawer(*RESOLUTION)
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
            print(f"[roblox] Added background music: {music_path.name}")
        except Exception as e:
            print(f"[roblox] Music mix failed ({e}), using voice only")
    final = clip.set_audio(final_audio) if final_audio else clip
    output_path = OUTPUT_DIR / f"{output_name}.mp4"
    final.write_videofile(str(output_path), fps=FPS, codec="libx264", audio_codec="aac", preset="medium", threads=4, logger=None)
    print(f"[roblox] Video saved → {output_path}")
    return output_path
