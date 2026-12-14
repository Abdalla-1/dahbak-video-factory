#!/usr/bin/env python3
"""Create a timestamped transcript from a video/audio file using local faster-whisper.

No API key or hosted inference is used. Requires FFmpeg and: pip install faster-whisper
The input asset is read-only; outputs are written to a separate directory.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def stamp(seconds: float, srt: bool = False) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    sep = "," if srt else "."
    return f"{h:02d}:{m:02d}:{sec:02d}{sep}{ms:03d}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=Path("transcript-output"))
    ap.add_argument("--model", choices=("tiny", "base", "small", "medium"), default="small")
    ap.add_argument("--language", default="ar", help="Language code; use auto for detection (default: ar)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    ap.add_argument("--compute-type", default="int8", help="CPU default: int8")
    args = ap.parse_args()

    if not args.input.is_file():
        print(f"Input not found: {args.input}", file=sys.stderr)
        return 2
    if not shutil.which("ffmpeg"):
        print("FFmpeg is required and must be available on PATH.", file=sys.stderr)
        return 2
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Install the optional local dependency: python -m pip install faster-whisper", file=sys.stderr)
        return 2

    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dahbak-transcribe-") as tmp:
        audio = Path(tmp) / "audio-16k-mono.wav"
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(args.input),
               "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(audio)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode:
            print(p.stderr[-3000:], file=sys.stderr)
            return 3

        model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
        lang = None if args.language.lower() == "auto" else args.language
        segments, info = model.transcribe(str(audio), language=lang, beam_size=5, vad_filter=True)
        rows = []
        for seg in segments:
            rows.append({
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": seg.text.strip()
            })

    payload = {
        "source_file": args.input.name,
        "engine": "faster-whisper (local)",
        "model": args.model,
        "language": info.language,
        "language_probability": round(float(info.language_probability), 4),
        "duration_seconds": round(float(info.duration), 3),
        "segments": rows,
        "limitations": [
            "Machine-generated transcript; Arabic dialect, names, numbers, and gold terminology require human verification.",
            "Word-level timestamps are not generated; segment timestamps are approximate.",
            "This transcript alone does not verify whether on-screen text matches narration."
        ]
    }
    (args.out / "transcript.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out / "transcript.txt").write_text("\n".join(x["text"] for x in rows) + "\n", encoding="utf-8")
    srt = []
    for i, row in enumerate(rows, 1):
        srt += [str(i), f'{stamp(row["start"], True)} --> {stamp(row["end"], True)}', row["text"], ""]
    (args.out / "transcript.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"Transcript segments: {len(rows)}")
    print(f"Detected language: {info.language} ({info.language_probability:.2%})")
    print(f"Outputs: {args.out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
