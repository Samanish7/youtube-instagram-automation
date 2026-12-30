"""
YouTube Shorts uploader using official Google API.
Requires one-time OAuth (client_secrets.json + credentials).
"""

import os
from pathlib import Path
from typing import Optional, Dict
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import YOUTUBE_CLIENT_SECRETS, YOUTUBE_CREDENTIALS, DEFAULT_HASHTAGS, CHANNEL_NAME

try:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("[youtube] google-api libraries not installed yet")

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def get_authenticated_service():
    if not GOOGLE_AVAILABLE:
        raise RuntimeError("google-api-python-client not installed")

    creds = None
    if YOUTUBE_CREDENTIALS.exists():
        creds = Credentials.from_authorized_user_file(str(YOUTUBE_CREDENTIALS), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not YOUTUBE_CLIENT_SECRETS.exists():
                raise FileNotFoundError(f"Missing {YOUTUBE_CLIENT_SECRETS}")
            flow = InstalledAppFlow.from_client_secrets_file(str(YOUTUBE_CLIENT_SECRETS), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(YOUTUBE_CREDENTIALS, "w") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def upload_short(video_path: str, title: str, description: str = "", tags: list = None, privacy: str = "public") -> Optional[Dict]:
    if not Path(video_path).exists():
        print(f"[youtube] File not found: {video_path}")
        return None

    try:
        youtube = get_authenticated_service()
    except Exception as e:
        print(f"[youtube] Auth failed: {e}")
        return None

    if tags is None:
        tags = DEFAULT_HASHTAGS.replace("#", "").split()

    full_title = f"{title} #Shorts"
    full_desc = f"{description}\n\n{DEFAULT_HASHTAGS}\n\nAutomated with zero-budget pipeline."

    body = {
        "snippet": {
            "title": full_title[:100],
            "description": full_desc,
            "tags": tags,
            "categoryId": "27"
        },
        "status": {
            "privacyStatus": privacy if privacy in ("public", "private", "unlisted") else "public",
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True
        }
    }

    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)

    print(f"[youtube] Uploading: {full_title}")
    try:
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"[youtube] Upload progress: {int(status.progress() * 100)}%")

        video_id = response["id"]
        url = f"https://youtube.com/shorts/{video_id}"
        print(f"[youtube] ✓ Uploaded → {url}")
        return {"id": video_id, "url": url, "title": full_title}
    except Exception as e:
        print(f"[youtube] Upload failed: {e}")
        return None
