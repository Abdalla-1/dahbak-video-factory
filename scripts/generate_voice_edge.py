#!/usr/bin/env python3
"""Generate Egyptian Arabic narration using the Edge Read Aloud service via edge-tts.

This is an unofficial client/service integration, not a guaranteed or SLA-backed API.
"""
import asyncio
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")
ALLOWED_VOICES = {"ar-EG-ShakirNeural", "ar-EG-SalmaNeural"}

async def main():
    if len(sys.argv) != 2 or not VALID_ID.fullmatch(sys.argv[1]):
        raise SystemExit("Usage: python scripts/generate_voice_edge.py SHORT_ID")

    folder = ROOT / "content" / "shorts" / sys.argv[1]
    config_path = folder / "script.json"
    if not config_path.is_file():
        raise SystemExit(f"Missing script: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    text = str(config.get("script", "")).strip()
    if not text:
        raise SystemExit("script.json must contain a non-empty 'script' field.")

    voice = str(config.get("voice", "ar-EG-ShakirNeural"))
    if voice not in ALLOWED_VOICES:
        voice = "ar-EG-ShakirNeural"

    try:
        import edge_tts
    except ImportError as exc:
        raise SystemExit("edge-tts is not installed. Run: python -m pip install edge-tts") from exc

    output = folder / "voice.mp3"
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(output))
    except Exception as exc:
        raise SystemExit(
            "Egyptian TTS request failed. The upstream service may be unavailable or "
            f"may have changed: {exc}"
        ) from exc

    if not output.is_file() or output.stat().st_size < 1000:
        raise SystemExit("TTS did not produce a valid audio file.")
    print(f"Generated {output} ({output.stat().st_size} bytes) using {voice}")

if __name__ == "__main__":
    asyncio.run(main())
