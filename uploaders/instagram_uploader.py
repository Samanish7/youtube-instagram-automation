"""
Instagram Reels uploader using instagrapi.
"""

from pathlib import Path
from typing import Optional, Dict
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, DEFAULT_HASHTAGS, TEMP_DIR

try:
    from instagrapi import Client
    INSTAGRAPI_AVAILABLE = True
except ImportError:
    INSTAGRAPI_AVAILABLE = False
    print("[instagram] instagrapi not installed yet")

SESSION_FILE = Path(__file__).parent.parent / "instagram_session.json"


def get_client():
    if not INSTAGRAPI_AVAILABLE:
        raise RuntimeError("instagrapi not installed")

    cl = Client()
    cl.delay_range = [1, 3]

    if SESSION_FILE.exists():
        try:
            cl.load_settings(SESSION_FILE)
            cl.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
            print("[instagram] Session restored")
            return cl
        except Exception:
            print("[instagram] Session expired, logging in fresh...")

    cl.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
    cl.dump_settings(SESSION_FILE)
    print("[instagram] Logged in and session saved")
    return cl


def upload_reel(video_path: str, caption: str = "", title: str = "") -> Optional[Dict]:
    if not Path(video_path).exists():
        print(f"[instagram] File not found: {video_path}")
        return None

    if not INSTAGRAM_USERNAME or not INSTAGRAM_PASSWORD:
        print("[instagram] Username/password not set in .env")
        return None

    try:
        cl = get_client()
    except Exception as e:
        print(f"[instagram] Login failed: {e}")
        return None

    full_caption = f"{title}\n\n{caption}\n\n{DEFAULT_HASHTAGS}"

    print(f"[instagram] Uploading Reel: {title}")
    try:
        media = cl.clip_upload(Path(video_path), caption=full_caption[:2200])
        media_id = media.id if hasattr(media, "id") else str(media)
        print(f"[instagram] ✓ Uploaded Reel ID: {media_id}")
        return {"id": media_id, "caption": full_caption}
    except Exception as e:
        print(f"[instagram] Upload failed: {e}")
        return None
