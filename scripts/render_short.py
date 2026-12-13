#!/usr/bin/env python3
"""Render a Short from an approved Gemini TTS WAV and a supplied visual background."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")

def run(args):
    return subprocess.run(args, check=True, text=True, capture_output=True)

def srt_time(seconds):
    ms = max(0, int(round(float(seconds) * 1000)))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"

def main():
    if len(sys.argv) != 2 or not VALID_ID.fullmatch(sys.argv[1]):
        raise SystemExit("Usage: python scripts/render_short.py SHORT_ID")
    short_id = sys.argv[1]
    folder = ROOT / "content" / "shorts" / short_id
    config_path = folder / "script.json"
    voice_path = folder / "voice.wav"
    background_path = folder / "background.mp4"
    output_dir = ROOT / "dist"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"{short_id}.mp4"
    srt_path = output_dir / f"{short_id}.srt"

    for required in (config_path, voice_path, background_path):
        if not required.is_file():
            raise SystemExit(f"Missing required approved asset: {required.relative_to(ROOT)}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    captions = config.get("captions")
    if not captions and config.get("segments"):
        captions = config["segments"]
    if not isinstance(captions, list) or not captions:
        raise SystemExit("script.json needs captions with start, end and text (or caption).")

    duration = float(run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_path)
    ]).stdout.strip())
    if duration <= 0:
        raise SystemExit("Approved WAV has invalid duration.")

    blocks, previous_end = [], 0.0
    for index, item in enumerate(captions, start=1):
        start, end = float(item["start"]), float(item["end"])
        caption = str(item.get("text", item.get("caption", ""))).strip()
        if not caption or start < 0 or end <= start or end > duration + 0.15:
            raise SystemExit(f"Invalid caption #{index}: check text and timing against voice.wav.")
        if start < previous_end:
            raise SystemExit(f"Caption #{index} overlaps the previous caption.")
        previous_end = end
        blocks.append(f"{index}\n{srt_time(start)} --> {srt_time(end)}\n{caption}\n")
    srt_path.write_text("\n".join(blocks), encoding="utf-8")

    subtitle_filter = (
        f"subtitles={srt_path.as_posix()}:"
        "force_style='FontName=Noto Sans Arabic,FontSize=22,"
        "Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,"
        "BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=250'"
    )
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,setsar=1,"
        "eq=contrast=1.04:saturation=1.08:brightness=-0.02,"
        + subtitle_filter
    )
    run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(background_path),
        "-i", str(voice_path), "-vf", vf,
        "-map", "0:v:0", "-map", "1:a:0", "-t", f"{duration:.3f}",
        "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-shortest", "-movflags", "+faststart", str(output_path)
    ])
    print(f"Rendered {output_path} using approved WAV ({duration:.2f}s); no TTS was called.")

if __name__ == "__main__":
    main()
