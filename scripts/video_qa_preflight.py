#!/usr/bin/env python3
"""Free, deterministic FFmpeg-based preflight for Dahbak videos.

This is a technical screening tool, not an AI creative/factual reviewer.
Requires ffmpeg and ffprobe on PATH. It never modifies the input video.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd)}\n{p.stderr[-2500:]}")
    return p.stdout


def ffmpeg_filter(path: Path, vf: str | None = None, af: str | None = None) -> str:
    cmd = ["ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:v:0?"]
    if vf:
        cmd += ["-vf", vf]
    if af:
        cmd = ["ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:a:0?", "-af", af]
    cmd += ["-f", "null", "-"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    # FFmpeg diagnostic filters report findings on stderr; nonzero can mean no mapped stream.
    return p.stderr


def parse_events(log: str, pattern: str) -> list[dict]:
    return [m.groupdict() for m in re.finditer(pattern, log)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--out", type=Path, default=Path("video-qa-report"))
    ap.add_argument("--expected-width", type=int, default=1080)
    ap.add_argument("--expected-height", type=int, default=1920)
    ap.add_argument("--expected-fps", default="30/1")
    ap.add_argument("--expected-duration", type=float, default=None)
    args = ap.parse_args()

    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            print(f"Missing dependency: {exe}", file=sys.stderr)
            return 2
    video = args.video.resolve()
    if not video.is_file():
        print(f"Video not found: {video}", file=sys.stderr)
        return 2

    probe = json.loads(run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ]))
    streams = probe.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v:
        print("No video stream found.", file=sys.stderr)
        return 3

    duration = float(probe.get("format", {}).get("duration") or v.get("duration") or 0)
    fps = v.get("avg_frame_rate", "0/0")
    width, height = int(v.get("width", 0)), int(v.get("height", 0))
    checks = []

    def check(name: str, ok: bool, detail: str, severity: str = "blocker") -> None:
        checks.append({"check": name, "status": "pass" if ok else "flag", "severity": severity if not ok else "none", "detail": detail})

    check("video_stream", True, f"{v.get('codec_name')} {width}x{height} at {fps}")
    check("vertical_resolution", width == args.expected_width and height == args.expected_height,
          f"Expected {args.expected_width}x{args.expected_height}; found {width}x{height}")
    check("frame_rate", fps == args.expected_fps,
          f"Expected {args.expected_fps}; found {fps}")
    check("audio_stream", a is not None, "Audio stream present" if a else "No audio stream found")
    check("duration", duration > 0 and (args.expected_duration is None or abs(duration-args.expected_duration) <= 0.15),
          f"Duration {duration:.3f}s" + (f"; expected {args.expected_duration:.3f}s" if args.expected_duration else ""))

    # Diagnostic filters; findings are retained with exact timestamps.
    v_log = ffmpeg_filter(video, vf="blackdetect=d=0.25:pix_th=0.10,freezedetect=n=-50dB:d=2")
    a_log = ffmpeg_filter(video, af="silencedetect=n=-45dB:d=1") if a else ""
    black = parse_events(v_log, r"black_start:(?P<start>[0-9.]+) black_end:(?P<end>[0-9.]+) black_duration:(?P<duration>[0-9.]+)")
    frozen = parse_events(v_log, r"freeze_start: (?P<start>[0-9.]+).*?freeze_duration: (?P<duration>[0-9.]+)")
    silence = parse_events(a_log, r"silence_start: (?P<start>[0-9.]+).*?silence_end: (?P<end>[0-9.]+).*?silence_duration: (?P<duration>[0-9.]+)")
    check("black_frames", not black, f"{len(black)} black interval(s)" if black else "No black interval >= 0.25s detected", "major")
    check("frozen_frames", not frozen, f"{len(frozen)} freeze interval(s)" if frozen else "No freeze interval >= 2s detected", "major")
    check("long_silence", not silence, f"{len(silence)} silence interval(s) >= 1s" if silence else "No silence interval >= 1s detected", "major")

    args.out.mkdir(parents=True, exist_ok=True)
    # Contact sheet: one frame every 2 seconds, with timestamp burned in.
    sheet = args.out / "contact-sheet.jpg"
    if duration > 0:
        vf = "fps=1/2,scale=270:-1,tile=4x"
        p = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video),
                            "-vf", vf, "-frames:v", "1", str(sheet)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if p.returncode:
            sheet = None

    report = {
        "asset": str(video.name),
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "duration_seconds": round(duration, 3),
        "video": {"codec": v.get("codec_name"), "width": width, "height": height, "fps": fps},
        "audio": None if not a else {"codec": a.get("codec_name"), "sample_rate": a.get("sample_rate"), "channels": a.get("channels")},
        "checks": checks,
        "events": {"black_intervals": black, "freeze_intervals": frozen, "silence_intervals": silence},
        "limitations": [
            "This is technical preflight only; it cannot judge story, factual accuracy, Arabic typography, scene relevance, visual appeal, or whether captions match speech.",
            "Black/freeze/silence detections are signals for review, not automatic proof of an error.",
            "Inspect contact-sheet.jpg and listen to the complete video before release."
        ],
        "contact_sheet": sheet.name if sheet and sheet.exists() else None
    }
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Dahbak video technical preflight",
        "",
        f"- Asset: `{video.name}`",
        f"- Duration: {duration:.3f}s",
        f"- Video: {v.get('codec_name')} / {width}x{height} / {fps}",
        f"- Audio: {a.get('codec_name') if a else 'MISSING'}",
        "",
        "## Checks",
        "",
        "| Check | Result | Severity | Detail |",
        "|---|---|---|---|"
    ]
    for c in checks:
        lines.append(f"| {c['check']} | {c['status']} | {c['severity']} | {c['detail']} |")
    lines += ["", "## Timestamped signals", ""]
    for label, events in (("Black intervals", black), ("Freeze intervals", frozen), ("Silence intervals", silence)):
        lines.append(f"### {label}")
        lines.append("")
        lines.append("None detected." if not events else "")
        for e in events:
            lines.append("- " + ", ".join(f"{k}: {val}s" for k, val in e.items()))
        lines.append("")
    lines += ["## Limitations", ""] + [f"- {x}" for x in report["limitations"]]
    if report["contact_sheet"]:
        lines += ["", f"Contact sheet: `{report['contact_sheet']}`"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report: {args.out / 'report.md'}")
    print(f"JSON:   {args.out / 'report.json'}")
    print(f"Contact sheet: {sheet if sheet and sheet.exists() else 'not generated'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
