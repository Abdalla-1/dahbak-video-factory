#!/usr/bin/env python3
"""Strict technical release gate for a rendered Dahbak YouTube Short.

A technical pass is not a semantic/visual approval and never authorizes public release.
The gate is deliberately fail-closed for incomplete production inputs.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "config" / "quality-baseline.json"


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, capture_output=True, text=True
    )
    return json.loads(result.stdout)


def fail(message):
    raise SystemExit("QUALITY GATE FAILED: " + message)


def main():
    if len(sys.argv) != 2:
        fail("Usage: python scripts/quality_gate.py SHORT_ID")
    short_id = sys.argv[1]
    if not short_id.replace("-", "").replace("_", "").isalnum() or len(short_id) > 40:
        fail("Invalid short_id.")
    folder = ROOT / "content" / "shorts" / short_id
    video = ROOT / "dist" / f"{short_id}.mp4"
    script_path = folder / "script.json"
    voice = folder / "voice.wav"
    sources = folder / "sources.md"
    if not video.is_file() or video.stat().st_size < 100_000:
        fail("MP4 is missing or suspiciously small.")
    if not script_path.is_file() or not voice.is_file():
        fail("Approved script.json and voice.wav must exist.")
    if not sources.is_file() or len(sources.read_text(encoding="utf-8").strip()) < 80:
        fail("sources.md with source and license records is required.")
    config = json.loads(script_path.read_text(encoding="utf-8"))
    scenes = config.get("scenes")
    if not isinstance(scenes, list) or len(scenes) < 6:
        fail("At least six scene records are required for a publishable Short.")
    seen = set()
    for i, scene in enumerate(scenes, 1):
        name = str(scene.get("image", "")).strip()
        image = (folder / name).resolve()
        if folder.resolve() not in image.parents or not image.is_file():
            fail(f"Scene {i} image is missing or outside its Short folder.")
        digest = subprocess.run(
            ["sha256sum", str(image)], check=True, capture_output=True, text=True
        ).stdout.split()[0]
        if digest in seen:
            fail(f"Duplicate image content at scene {i}.")
        seen.add(digest)

    meta = probe(video)
    streams = meta.get("streams", [])
    v = next((x for x in streams if x.get("codec_type") == "video"), None)
    a = next((x for x in streams if x.get("codec_type") == "audio"), None)
    if not v or not a:
        fail("Video and audio streams are both required.")
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))["reference_specs"]
    if (int(v.get("width", 0)), int(v.get("height", 0))) != (baseline["width"], baseline["height"]):
        fail("Resolution does not meet the approved 1080x1920 baseline.")
    fps_parts = str(v.get("avg_frame_rate", "0/1")).split("/")
    fps = float(fps_parts[0]) / max(1.0, float(fps_parts[1]))
    if abs(fps - baseline["fps"]) > 0.05:
        fail(f"Frame rate {fps:.3f} does not meet the 30fps baseline.")
    duration = float(meta.get("format", {}).get("duration", 0))
    voice_duration = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(voice)],
        check=True, capture_output=True, text=True
    ).stdout.strip())
    if duration < voice_duration or duration > voice_duration + 8:
        fail(f"Unexpected video duration {duration:.2f}s for {voice_duration:.2f}s voice.")
    if config.get("transcribe_audio") is not True:
        fail("Publish gate requires word-timed captions generated from the final WAV (transcribe_audio=true).")
    print(json.dumps({
        "status": "technical_pass",
        "short_id": short_id,
        "resolution": f"{v['width']}x{v['height']}",
        "fps": round(fps, 3),
        "duration_seconds": round(duration, 2),
        "voice_seconds": round(voice_duration, 2),
        "scene_count": len(scenes),
        "unique_scene_images": len(seen),
        "audio_stream": True,
        "source_notes": True,
        "publishing_approval": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
