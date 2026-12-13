#!/usr/bin/env python3
"""Render a Short from approved Gemini WAV, timed captions and per-scene images."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")
FPS = 30
W, H = 1080, 1920

def run(args):
    return subprocess.run(args, check=True, text=True, capture_output=True)

def duration_of(path):
    return float(run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ]).stdout.strip())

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
    output_dir = ROOT / "dist"
    work_dir = output_dir / short_id
    output_dir.mkdir(exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{short_id}.mp4"
    srt_path = work_dir / f"{short_id}.srt"

    for required in (config_path, voice_path):
        if not required.is_file():
            raise SystemExit(f"Missing required approved asset: {required.relative_to(ROOT)}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    scenes = config.get("scenes", [])
    captions = config.get("captions", [])
    if not isinstance(scenes, list) or not scenes:
        raise SystemExit("script.json needs scenes: [{start,end,image}, ...].")
    if not isinstance(captions, list) or not captions:
        raise SystemExit("script.json needs captions: [{start,end,text}, ...].")

    voice_duration = duration_of(voice_path)
    if voice_duration <= 0:
        raise SystemExit("Approved WAV has invalid duration.")

    normalized_scenes = []
    previous_end = 0.0
    for index, scene in enumerate(scenes, start=1):
        start, end = float(scene["start"]), float(scene["end"])
        image_name = str(scene["image"]).strip()
        image_path = (folder / image_name).resolve()
        if folder.resolve() not in image_path.parents:
            raise SystemExit(f"Scene #{index}: image must be inside the Short folder.")
        if not image_path.is_file():
            raise SystemExit(f"Scene #{index}: missing image {image_name}")
        if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise SystemExit(f"Scene #{index}: use JPG, PNG or WEBP images.")
        if start < 0 or end <= start or end > voice_duration + 0.15:
            raise SystemExit(f"Scene #{index}: invalid timing.")
        if abs(start - previous_end) > 0.15:
            raise SystemExit(f"Scene #{index}: scene timings must be continuous; expected start near {previous_end:.2f}s.")
        normalized_scenes.append((start, end, image_path))
        previous_end = end
    if abs(previous_end - voice_duration) > 0.35:
        raise SystemExit(f"Scene coverage ends at {previous_end:.2f}s but WAV is {voice_duration:.2f}s.")

    blocks = []
    previous_end = 0.0
    for index, item in enumerate(captions, start=1):
        start, end = float(item["start"]), float(item["end"])
        caption = str(item.get("text", item.get("caption", ""))).strip()
        if not caption or start < 0 or end <= start or end > voice_duration + 0.15:
            raise SystemExit(f"Caption #{index}: invalid text or timing.")
        if start < previous_end:
            raise SystemExit(f"Caption #{index}: overlaps previous caption.")
        previous_end = end
        blocks.append(f"{index}\n{srt_time(start)} --> {srt_time(end)}\n{caption}\n")
    srt_path.write_text("\n".join(blocks), encoding="utf-8")

    clips = []
    for index, (start, end, image_path) in enumerate(normalized_scenes, start=1):
        clip_path = work_dir / f"scene_{index:02}.mp4"
        seconds = end - start
        # Give every still a distinct, gentle camera move to avoid a slideshow feel.
        frames = max(1, int(round(seconds * FPS)))
        motion = index % 4
        if motion == 0:  # drift left to right
            x_expr = f"(iw-iw/zoom)*on/{frames}"
            y_expr = "ih/2-(ih/zoom/2)"
            zoom_step = "0.00055"
        elif motion == 1:  # drift right to left
            x_expr = f"(iw-iw/zoom)*(1-on/{frames})"
            y_expr = "ih/2-(ih/zoom/2)"
            zoom_step = "0.00048"
        elif motion == 2:  # gentle upward move
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = f"(ih-ih/zoom)*on/{frames}"
            zoom_step = "0.00052"
        else:  # gentle downward move
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = f"(ih-ih/zoom)*(1-on/{frames})"
            zoom_step = "0.00046"
        vf = (
            "scale=1280:2276:force_original_aspect_ratio=increase,"
            "crop=1280:2276,"
            f"zoompan=z='min(zoom+{zoom_step},1.075)':"
            f"x='{x_expr}':y='{y_expr}':d=1:s=1080x1920:fps={FPS},"
            "setsar=1,format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS),
            "-t", f"{seconds:.3f}", "-i", str(image_path),
            "-vf", vf, "-an", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            str(clip_path)
        ])
        clips.append(clip_path)

    concat_path = work_dir / "scenes.txt"
    concat_path.write_text(
        "".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8"
    )
    silent_video = work_dir / "picture_track.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_path),
        "-c", "copy", "-movflags", "+faststart", str(silent_video)
    ])

    subtitle_filter = (
        f"subtitles={srt_path.as_posix()}:"
        "fontsdir=/usr/share/fonts/truetype/noto:"
        "force_style='FontName=Noto Sans Arabic,FontSize=27,"
        "Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101420,"
        "BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=190'"
    )
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(voice_path),
        "-vf", subtitle_filter, "-map", "0:v:0", "-map", "1:a:0",
        "-t", f"{voice_duration:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-shortest", "-movflags", "+faststart",
        str(output_path)
    ])
    print(
        f"Rendered {output_path}; {len(normalized_scenes)} image scenes; "
        f"{voice_duration:.2f}s; approved WAV used unchanged; no TTS called."
    )

if __name__ == "__main__":
    main()
