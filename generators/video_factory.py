"""
Unified video factory – picks the right generator based on style.
"""

from pathlib import Path
from typing import Dict
import sys
sys.path.append(str(Path(__file__).parent.parent))

from generators.script_generator import generate_script
from generators.tts import generate_voiceover
from generators.stickman_generator import generate_stickman_video
from generators.roblox_style_generator import generate_roblox_video
from generators.kinetic_generator import generate_kinetic_video
from config import OUTPUT_DIR
import time


def create_video(style: str = "stickman", use_llm: bool = False, topic: str = None) -> Dict:
    print(f"\n{'='*50}")
    print(f"Creating {style.upper()} video...")
    print(f"{'='*50}")

    story = generate_script(style=style, use_llm=use_llm, topic=topic)
    print(f"Title: {story['title']}")
    print(f"Scenes: {len(story['scenes'])}")

    safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in story["title"])[:40]
    timestamp = int(time.time())
    audio_name = f"{style}_{safe_title}_{timestamp}"
    audio_path = generate_voiceover(story["full_script"], output_name=audio_name)

    video_name = f"{style}_{safe_title}_{timestamp}"
    if style == "stickman":
        video_path = generate_stickman_video(story, audio_path, video_name)
    elif style == "roblox":
        video_path = generate_roblox_video(story, audio_path, video_name)
    else:
        video_path = generate_kinetic_video(story, audio_path, video_name)

    result = {
        "title": story["title"],
        "style": style,
        "script": story["full_script"],
        "video_path": str(video_path),
        "audio_path": str(audio_path),
        "scenes": story["scenes"],
        "source": story.get("source", "template")
    }
    print(f"✓ Video ready: {video_path}")
    return result


def create_batch(count: int = 5, styles: list = None, use_llm: bool = False) -> list:
    if styles is None:
        styles = ["stickman", "roblox", "kinetic"]
    results = []
    for i in range(count):
        style = styles[i % len(styles)]
        try:
            result = create_video(style=style, use_llm=use_llm)
            results.append(result)
        except Exception as e:
            print(f"✗ Failed to create video {i+1}: {e}")
    return results
