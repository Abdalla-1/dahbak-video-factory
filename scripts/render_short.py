#!/usr/bin/env python3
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
    voice_path = folder / "voice.mp3"
    background_path = folder / "background.mp4"
    output_dir = ROOT / "dist"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"{short_id}.mp4"
    srt_path = output_dir / f"{short_id}.srt"

    if not config_path.is_file():
        raise SystemExit(f"Missing {config_path}")
    if not voice_path.is_file():
        raise SystemExit(f"Missing {voice_path}; add the approved voice track.")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    captions = config.get("captions", [])
    if not captions:
        raise SystemExit("script.json must contain a non-empty captions array.")

    duration = float(run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_path)
    ]).stdout.strip())
    if duration <= 0:
        raise SystemExit("Voice track has invalid duration.")

    blocks = []
    previous_end = 0.0
    for index, item in enumerate(captions, start=1):
        start, end = float(item["start"]), float(item["end"])
        caption = str(item["text"]).strip().replace("\r", " ").replace("\n", " ")
        if not caption or start < 0 or end <= start or end > duration + 0.25:
            raise SystemExit(f"Invalid caption #{index}: check timing and text.")
        if start < previous_end:
            raise SystemExit(f"Caption #{index} overlaps the previous caption.")
        previous_end = end
        blocks.append(f"{index}\n{srt_time(start)} --> {srt_time(end)}\n{caption}\n")
    srt_path.write_text("\n".join(blocks), encoding="utf-8")

    subtitle_filter = (
        f"subtitles={srt_path.as_posix()}:"
        "force_style='FontName=DejaVu Sans,FontSize=18,"
        "PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,"
        "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=180'"
    )
    if background_path.is_file():
        video_input = ["-stream_loop", "-1", "-i", str(background_path)]
        video_filter = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    else:
        video_input = ["-f", "lavfi", "-i", "color=c=0x101820:s=1080x1920:r=30"]
        video_filter = "null"

    run([
        "ffmpeg", "-y", *video_input, "-i", str(voice_path),
        "-vf", f"{video_filter},{subtitle_filter}",
        "-map", "0:v:0", "-map", "1:a:0", "-t", f"{duration:.3f}",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(output_path)
    ])
    print(f"Rendered: {output_path} ({duration:.2f}s)")

if __name__ == "__main__":
    main()
