#!/usr/bin/env python3
"""Upload a quality-gated Dahbak MP4 as PRIVATE for owner review. Never publishes."""
import json
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


def require(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: upload_youtube_private.py VIDEO.mp4 SHORT_FOLDER")
    video_path = Path(sys.argv[1])
    folder = Path(sys.argv[2])
    if not video_path.is_file() or video_path.stat().st_size < 100_000:
        raise SystemExit("Quality-gated MP4 is missing or too small.")
    meta_path = folder / "script.json"
    if not meta_path.is_file():
        raise SystemExit("Short script.json is missing.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    title = str(meta.get("youtube_title") or meta.get("title") or "").strip()
    description = str(meta.get("youtube_description") or meta.get("description") or "").strip()
    tags = meta.get("hashtags", [])
    if not title or len(title) > 100:
        raise SystemExit("script.json needs a YouTube title between 1 and 100 characters.")
    if not description:
        raise SystemExit("script.json needs a YouTube description.")
    if not isinstance(tags, list):
        tags = []
    tags = [str(x).lstrip("#")[:30] for x in tags if str(x).strip()][:15]

    client_id = require("YOUTUBE_CLIENT_ID")
    client_secret = require("YOUTUBE_CLIENT_SECRET")
    refresh_token = require("YOUTUBE_REFRESH_TOKEN")
    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube.readonly"]
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)

    channel = youtube.channels().list(part="id,snippet", mine=True).execute()
    items = channel.get("items", [])
    if len(items) != 1:
        raise SystemExit("OAuth account did not resolve to exactly one YouTube channel.")
    channel_id = items[0]["id"]
    expected_channel = os.environ.get("YOUTUBE_CHANNEL_ID", "").strip()
    if expected_channel and expected_channel != channel_id:
        raise SystemExit("Authenticated YouTube channel ID does not match YOUTUBE_CHANNEL_ID.")

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27",
            "defaultLanguage": "ar"
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Private upload progress: {int(status.progress() * 100)}%")
    video_id = response.get("id")
    if not video_id:
        raise SystemExit("YouTube upload returned no video ID.")
    verify = youtube.videos().list(part="status,snippet", id=video_id).execute()
    uploaded = verify.get("items", [])
    if len(uploaded) != 1 or uploaded[0].get("status", {}).get("privacyStatus") != "private":
        raise SystemExit("Upload could not be verified as private; stop for manual investigation.")
    print(json.dumps({
        "status": "private_upload_verified",
        "video_id": video_id,
        "channel_id": channel_id,
        "privacy_status": "private",
        "watch_url": f"https://www.youtube.com/watch?v={video_id}",
        "public_scheduling": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
