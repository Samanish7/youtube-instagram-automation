import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "output")
TEMP_DIR = BASE_DIR / os.getenv("TEMP_DIR", "temp")
ASSETS_DIR = BASE_DIR / "assets"

OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

VIDEOS_PER_DAY = int(os.getenv("VIDEOS_PER_DAY", 5))
DEFAULT_DURATION = int(os.getenv("DEFAULT_VIDEO_DURATION", 30))
FPS = 24
RESOLUTION = (1080, 1920)

STYLES = ["stickman", "roblox", "kinetic"]

YOUTUBE_CLIENT_SECRETS = BASE_DIR / os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
YOUTUBE_CREDENTIALS = BASE_DIR / os.getenv("YOUTUBE_CREDENTIALS_FILE", "youtube_credentials.json")

INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME", "")
INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

CHANNEL_NAME = os.getenv("CHANNEL_NAME", "Auto Stories")
DEFAULT_HASHTAGS = os.getenv("DEFAULT_HASHTAGS", "#shorts #story #animation #viral")
