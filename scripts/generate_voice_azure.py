#!/usr/bin/env python3
"""Generate Egyptian Arabic narration with Azure AI Speech F0 (free tier)."""
import json
import os
import sys
import urllib.error
import urllib.request
import xml.sax.saxutils as xml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = __import__("re").compile(r"^[a-zA-Z0-9_-]{1,40}$")

def main():
    if len(sys.argv) != 2 or not VALID_ID.fullmatch(sys.argv[1]):
        raise SystemExit("Usage: python scripts/generate_voice_azure.py SHORT_ID")
    key = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    region = os.environ.get("AZURE_SPEECH_REGION", "").strip()
    if not key or not region:
        raise SystemExit(
            "Missing AZURE_SPEECH_KEY or AZURE_SPEECH_REGION. "
            "Add them as GitHub Actions repository secrets; never commit keys."
        )

    folder = ROOT / "content" / "shorts" / sys.argv[1]
    config_path = folder / "script.json"
    if not config_path.is_file():
        raise SystemExit(f"Missing script: {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    text = str(config.get("script", "")).strip()
    if not text:
        raise SystemExit("script.json must contain a non-empty 'script' field.")

    voice = str(config.get("voice", "ar-EG-ShakirNeural"))
    allowed = {"ar-EG-ShakirNeural", "ar-EG-SalmaNeural"}
    if voice not in allowed:
        voice = "ar-EG-ShakirNeural"

    ssml = (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
        'xml:lang="ar-EG"><voice name="' + voice + '">'
        + xml.escape(text) + '</voice></speak>'
    )
    url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"
    request = urllib.request.Request(
        url,
        data=ssml.encode("utf-8"),
        headers={
            "Ocp-Apim-Subscription-Key": key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "User-Agent": "DahbakVideoFactory/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            audio = response.read()
            content_type = response.headers.get("Content-Type", "")
    except urllib.error.HTTPError as exc:
        detail = exc.read(1200).decode("utf-8", errors="replace")
        raise SystemExit(f"Azure Speech HTTP {exc.code}: {detail}") from exc
    except Exception as exc:
        raise SystemExit(f"Azure Speech request failed: {exc}") from exc

    if not audio or "audio" not in content_type.lower():
        raise SystemExit(f"Azure returned no audio (Content-Type: {content_type}).")
    out = folder / "voice.mp3"
    out.write_bytes(audio)
    print(f"Generated {out} ({len(audio)} bytes) using {voice}")

if __name__ == "__main__":
    main()
