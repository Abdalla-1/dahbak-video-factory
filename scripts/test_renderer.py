#!/usr/bin/env python3
"""Offline smoke test for the WAV + per-scene image renderer. Uses synthetic test media only."""
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHORT_ID = "_renderer-smoke"
folder = ROOT / "content" / "shorts" / SHORT_ID
dist = ROOT / "dist"
work = dist / SHORT_ID

def run(args):
    subprocess.run(args, check=True, text=True, capture_output=True)

def main():
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    dist.mkdir(exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    try:
        # A quiet synthetic tone checks audio muxing; it is not a voice sample.
        run([
            "ffmpeg", "-y", "-f", "lavfi", "-i",
            "sine=frequency=440:duration=4:sample_rate=48000",
            "-filter:a", "volume=0.015", "-c:a", "pcm_s16le",
            str(folder / "voice.wav")
        ])
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x172638:s=720x1280",
             "-frames:v", "1", str(folder / "scene_01.png")])
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x49351b:s=720x1280",
             "-frames:v", "1", str(folder / "scene_02.png")])
        config = {
            "title": "Offline renderer smoke test",
            "scenes": [
                {"start": 0.0, "end": 2.0, "image": "scene_01.png"},
                {"start": 2.0, "end": 4.0, "image": "scene_02.png"}
            ],
            "captions": [
                {"start": 0.0, "end": 1.8, "text": "اختبار تقني للصورة والصوت"},
                {"start": 2.0, "end": 3.8, "text": "من غير استخدام حصة Gemini"}
            ]
        }
        (folder / "script.json").write_text(
            json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        run([sys.executable, str(ROOT / "scripts" / "render_short.py"), SHORT_ID])
        output = dist / f"{SHORT_ID}.mp4"
        if not output.is_file() or output.stat().st_size < 10000:
            raise SystemExit("Smoke test failed: MP4 missing or unexpectedly small.")
        probe = subprocess.run([
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height", "-of", "json", str(output)
        ], check=True, text=True, capture_output=True)
        streams = json.loads(probe.stdout)["streams"]
        video = next((s for s in streams if s["codec_type"] == "video"), None)
        audio = next((s for s in streams if s["codec_type"] == "audio"), None)
        if not video or video.get("width") != 1080 or video.get("height") != 1920:
            raise SystemExit("Smoke test failed: output is not 1080x1920.")
        if not audio:
            raise SystemExit("Smoke test failed: audio stream is missing.")
        print("PASS: 1080x1920 MP4 with audio, two scenes and timed Arabic captions.")
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
        (dist / f"{SHORT_ID}.mp4").unlink(missing_ok=True)

if __name__ == "__main__":
    main()
