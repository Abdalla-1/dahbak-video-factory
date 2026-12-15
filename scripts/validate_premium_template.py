#!/usr/bin/env python3
"""Enforce the Dahbak premium vertical template before rendering."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHORT = ROOT / "content/shorts/karat-24-vs-21"
TEMPLATE = ROOT / "templates/dahbak-premium-vertical-v1/template.json"

def fail(message):
    raise SystemExit("PREMIUM TEMPLATE CHECK FAILED: " + message)

def main():
    template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    script = json.loads((SHORT / "script.json").read_text(encoding="utf-8"))
    audio = SHORT / "voice.wav"
    if not audio.is_file():
        fail("approved voice.wav is missing")
    canvas = template.get("canvas", {})
    if (canvas.get("width"), canvas.get("height"), canvas.get("fps"), canvas.get("aspect_ratio")) != (1080, 1920, 30, "9:16"):
        fail("canvas must be 1080x1920, 30fps, 9:16")
    duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio)
    ], text=True).strip())
    scenes = script.get("scenes", [])
    if not scenes:
        fail("script has no scenes")
    previous = 0.0
    hashes = set()
    for index, scene in enumerate(scenes, 1):
        start, end = float(scene["start"]), float(scene["end"])
        if abs(start - previous) > 0.15 or end <= start:
            fail(f"scene {index} has a gap, overlap, or invalid duration")
        if end > duration + 0.15:
            fail(f"scene {index} extends beyond the approved narration")
        image = (SHORT / scene["image"]).resolve()
        if SHORT.resolve() not in image.parents or not image.is_file():
            fail(f"scene {index} image is missing or outside the Short folder")
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        if digest in hashes:
            fail(f"scene {index} reuses an identical image")
        hashes.add(digest)
        previous = end
    if abs(previous - duration) > 0.35:
        fail(f"scene coverage ({previous:.2f}s) does not match approved audio ({duration:.2f}s)")
    if template.get("timing", {}).get("source_of_truth") != "voice.wav":
        fail("audio must remain the timing source of truth")
    if template.get("typography", {}).get("rtl") is not True:
        fail("Arabic right-to-left typography must be enabled")
    if template.get("quality_gates", {}).get("audio_video_sync") is not True:
        fail("audio/video synchronization gate is disabled")
    if template.get("end_card", {}).get("duration_seconds") != 3.2:
        fail("end card must remain 3.2 seconds")
    print(f"Premium template checks passed: {len(scenes)} unique scenes, {duration:.2f}s approved audio, 1080x1920/30fps.")

if __name__ == "__main__":
    main()
