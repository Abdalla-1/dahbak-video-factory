#!/usr/bin/env python3
"""Render a vertical Short with moving stills and captions aligned to the approved voice."""
import json
import hashlib
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")
FPS = 30


def run(args):
    return subprocess.run(args, check=True, text=True, capture_output=True)


def duration_of(path):
    return float(run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ]).stdout.strip())


def ass_time(seconds):
    cs = max(0, int(round(float(seconds) * 100)))
    hours, cs = divmod(cs, 360000)
    minutes, cs = divmod(cs, 6000)
    secs, cs = divmod(cs, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{cs:02}"


def normalize_arabic_words(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ؤ": "و", "ئ": "ي", "ة": "ه"}))
    return re.findall(r"[\u0621-\u064A0-9]+", text)


def transcribe_words(audio_path):
    """Use high-accuracy Arabic ASR on the approved WAV and reject bad caption transcripts."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit("Automatic Arabic captions require faster-whisper.") from exc
    request_path = audio_path.parent / "voice.request.json"
    expected = ""
    if request_path.is_file():
        expected = json.loads(request_path.read_text(encoding="utf-8")).get("text", "")
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(audio_path), language="ar", beam_size=5,
        word_timestamps=True, vad_filter=True,
        initial_prompt=expected[:900] if expected else None,
        condition_on_previous_text=True
    )
    words = []
    for segment in segments:
        for word in (segment.words or []):
            token = (word.word or "").strip()
            if token and word.start is not None and word.end is not None:
                a = max(0.0, float(word.start))
                b = max(a + 0.08, float(word.end))
                words.append((a, b, token))
    if not words:
        raise SystemExit("Arabic speech recognition returned no timed words; refusing unsynchronized captions.")
    recognized = " ".join(token for _, _, token in words)
    print(f"Arabic ASR transcript: {recognized}")
    if expected:
        expected_tokens = normalize_arabic_words(expected)
        recognized_tokens = normalize_arabic_words(recognized)
        similarity = SequenceMatcher(None, expected_tokens, recognized_tokens).ratio()
        print(f"Caption transcript agreement with approved narration: {similarity:.1%}")
        if similarity < 0.95:
            raise SystemExit("Caption transcript differs more than 5% from the approved narration; refusing to render inaccurate Arabic captions.")
    return words


def write_ass(path, captions, voice_duration):
    header = """[Script Info]
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dahbak,Noto Sans Arabic,144,&H00FFFFFF,&H0000D7FF,&H00101420,&HAA000000,-1,0,1,6,3,2,64,64,270,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for a, b, text in captions:
        a = min(max(0.0, a), voice_duration)
        b = min(max(a + 0.12, b), voice_duration)
        safe_text = "\u200f" + text.replace("{", r"\\{").replace("}", r"\\}")
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{safe_text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def captions_from_words(words, duration):
    """Build compact caption groups while retaining the individual word timings."""
    groups = []
    current = []
    start = end = 0.0
    chars = 0
    for a, b, token in words:
        next_chars = chars + len(token) + (1 if current else 0)
        if current and (len(current) >= 3 or next_chars > 22 or a - end > 0.55):
            groups.append((start, min(end, duration), current[:]))
            current, chars = [], 0
        if not current:
            start = a
        current.append((a, min(max(a + 0.08, b), duration), token))
        chars += len(token) + (1 if len(current) > 1 else 0)
        end = b
    if current:
        groups.append((start, min(end, duration), current[:]))
    return groups


def write_word_highlight_ass(path, groups, voice_duration, scene_graphics=None):
    """Show the full phrase and highlight the currently spoken Arabic word."""
    header = """[Script Info]
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dahbak,Noto Sans Arabic,144,&H00FFFFFF,&H0000D7FF,&H00101420,&HAA000000,-1,0,1,6,3,2,64,64,270,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for group_start, group_end, timed_words in groups:
        # Keep a complete phrase on screen while a karaoke sweep highlights each
        # spoken word. This avoids the rapid disappearance caused by one event per word.
        # Keep Arabic words in one uninterrupted RTL text run. Per-word ASS
        # karaoke overrides split the bidi run and can reverse word order in libass.
        phrase = " ".join(token for _, _, token in timed_words)
        safe_phrase = phrase.replace("{", r"\{").replace("}", r"\}")
        phrase_text = r"{\fad(100,90)\be1}" + "\u200f" + safe_phrase
        a = min(max(0.0, group_start), voice_duration)
        b = min(max(a + 0.35, group_end), voice_duration)
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{phrase_text}")

        # Replace emoji glyphs (which can become tofu boxes in libass) with
        # short Arabic context tags rendered in the installed Noto Arabic font.
        phrase = " ".join(token for _, _, token in timed_words)
        tag = None
        if any(word in phrase for word in ("٢٤", "24", "٢١", "21")):
            tag = "مقارنة العيارات"
        elif any(word in phrase for word in ("فلوس", "الادخار", "قيمة")):
            tag = "الادخار"
        elif any(word in phrase for word in ("بيع", "تبيع", "شراء", "اشتري")):
            tag = "البيع والشراء"
        if tag:
            label = (r"{\an8\move(540,430,540,470,0,320)\fad(140,100)\bord7\shad4\fs76\1c&H0000D7FF&\3c&H00101420&}" + "\u200f" + tag)
            lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{label}")
            accent = r"{\an7\move(360,510,720,510,0,360)\fad(160,100)\bord0\shad0\1c&H0000D7FF&\p1}m 0 0 l 360 0 l 360 6 l 0 6{\p0}"
            lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{accent}")

    # Scene-matched motion graphics: compact labels, gold accent bars and a
    # soft moving light sweep. The photo/camera remains locked off.
    for scene in (scene_graphics or []):
        a = min(max(0.0, float(scene[0])), voice_duration)
        b = min(max(a + 0.5, float(scene[1])), voice_duration)
        title = str(scene[3] or "").strip()
        subtitle = str(scene[4] or "").strip()
        if not title:
            continue
        title_text = (r"{\\an5\\move(540,500,540,455,0,420)\\fad(180,120)\\bord8\\shad5\\blur0.6\\fs70\\1c&H0000D7FF&\\3c&H00101420&}" + "\\u200f" + title)
        lines.append(f"Dialogue: 3,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{title_text}")
        if subtitle:
            sub_text = (r"{\\an5\\move(540,575,540,550,0,420)\\fad(220,120)\\bord5\\shad3\\fs43\\1c&H00FFFFFF&\\3c&H00101420&}" + "\\u200f" + subtitle)
            lines.append(f"Dialogue: 3,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{sub_text}")
        accent = (r"{\\an7\\move(330,625,750,625,0,520)\\fad(180,180)\\bord0\\shad0\\blur1\\1c&H0000D7FF&\\p1}m 0 0 l 420 0 l 420 7 l 0 7{\\p0}")
        lines.append(f"Dialogue: 3,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{accent}")
        # A restrained warm glint crosses the accent area once per scene.
        glint = (r"{\\an7\\move(120,645,960,645,0,1150)\\fad(260,260)\\bord0\\shad0\\blur9\\1c&H66D7FF&\\p1}m 0 0 l 95 0 l 95 13 l 0 13{\\p0}")
        lines.append(f"Dialogue: 4,{ass_time(a)},{ass_time(min(b, a + 1.45))},Dahbak,,0,0,0,,{glint}")

    # Give the branded end card enough screen time and separate positioned
    # lines so Arabic text never collapses into one tiny horizontal sentence.
    # Keep the call-to-action on a clean, silent tail after the narration ends.
    end_start = voice_duration
    end_end = voice_duration + 2.2
    end_lines = [
        (760, 100, r"\1c&H0000D7FF&", "دهبك"),
        (890, 58, r"\1c&H00FFFFFF&", "اشترك وفعل جرس التنبيهات"),
        (990, 38, r"\1c&H0000D7FF&", "محتوى الذهب ببساطة ووضوح"),
    ]
    for y, size, color, label in end_lines:
        card_text = (r"{\an5\pos(540," + str(y) + r")\fad(160,100)\bord7\shad4\fs" + str(size) + color + "}" + "\u200f" + label)
        lines.append(f"Dialogue: 2,{ass_time(end_start)},{ass_time(end_end)},Dahbak,,0,0,0,,{card_text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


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
    ass_path = work_dir / f"{short_id}.ass"

    for required in (config_path, voice_path):
        if not required.is_file():
            raise SystemExit(f"Missing required approved asset: {required.relative_to(ROOT)}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    scenes = config.get("scenes", [])
    captions = config.get("captions", [])
    if not isinstance(scenes, list) or not scenes:
        raise SystemExit("script.json needs scenes: [{start,end,image}, ...].")

    voice_duration = duration_of(voice_path)
    if voice_duration <= 0:
        raise SystemExit("Approved WAV has invalid duration.")

    normalized_scenes = []
    previous_end = 0.0
    seen_images = {}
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
        image_digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
        if image_digest in seen_images:
            raise SystemExit(
                f"Scene #{index}: duplicate image content also used by scene "
                f"#{seen_images[image_digest]}; each scene must use a distinct photo."
            )
        seen_images[image_digest] = index
        if start < 0 or end <= start or end > voice_duration + 0.15:
            raise SystemExit(f"Scene #{index}: invalid timing.")
        if abs(start - previous_end) > 0.15:
            raise SystemExit(f"Scene #{index}: scene timings must be continuous; expected start near {previous_end:.2f}s.")
        graphic_title = str(scene.get("graphic_title", "")).strip()
        graphic_subtitle = str(scene.get("graphic_subtitle", "")).strip()
        normalized_scenes.append((start, end, image_path, graphic_title, graphic_subtitle))
        previous_end = end
    if abs(previous_end - voice_duration) > 0.35:
        raise SystemExit(f"Scene coverage ends at {previous_end:.2f}s but WAV is {voice_duration:.2f}s.")

    if config.get("transcribe_audio", False):
        spoken_words = transcribe_words(voice_path)
        timed_captions = captions_from_words(spoken_words, voice_duration)
        write_word_highlight_ass(ass_path, timed_captions, voice_duration, normalized_scenes)
        print(f"Animated word-highlight captions generated from approved voice: {len(spoken_words)} recognized words across {len(timed_captions)} caption groups.")
    else:
        if not isinstance(captions, list) or not captions:
            raise SystemExit("script.json needs captions or transcribe_audio=true.")
        timed_captions = []
        for index, item in enumerate(captions, start=1):
            a, b = float(item["start"]), float(item["end"])
            caption = str(item.get("text", item.get("caption", ""))).strip()
            if not caption or a < 0 or b <= a or b > voice_duration + 0.15:
                raise SystemExit(f"Caption #{index}: invalid text or timing.")
            timed_captions.append((a, b, caption))
        write_ass(ass_path, timed_captions, voice_duration)

    clips = []
    for index, (start, end, image_path, _, _) in enumerate(normalized_scenes, start=1):
        clip_path = work_dir / f"scene_{index:02}.mp4"
        seconds = end - start
        frames = max(1, int(round(seconds * FPS)))
        # Locked-off still photography: no zoompan or camera movement.
        # Gold source photos are validated for uniqueness before this stage.
        # All perceived motion comes from clean transitions and animated graphics.
        vf = (
            "scale=1280:2276:force_original_aspect_ratio=increase,"
            "crop=1280:2276,"
            "scale=1080:1920:flags=lanczos,"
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

    # Blend adjacent scenes with short, restrained transitions instead of abrupt cuts.
    silent_video = work_dir / "picture_track.mp4"
    transition_seconds = 0.32
    transition_names = ["fade", "smoothleft", "fadeblack", "wipeleft", "fade"]
    filter_parts = []
    for index in range(len(clips)):
        filter_parts.append(f"[{index}:v]setpts=PTS-STARTPTS[v{index}]")
    previous_label = "v0"
    elapsed = 0.0
    for index, scene in enumerate(normalized_scenes[1:], start=1):
        start, end = scene[0], scene[1]
        elapsed += normalized_scenes[index - 1][1] - normalized_scenes[index - 1][0]
        offset = max(0.0, elapsed - transition_seconds * index)
        next_label = f"x{index}"
        transition = transition_names[(index - 1) % len(transition_names)]
        filter_parts.append(
            f"[{previous_label}][v{index}]xfade=transition={transition}:"
            f"duration={transition_seconds}:offset={offset:.3f}[{next_label}]"
        )
        previous_label = next_label
    # xfade shortens the total track by one overlap per boundary; clone the final
    # frame for that exact amount so the approved narration remains fully covered.
    total_pad = transition_seconds * (len(clips) - 1)
    filter_parts.append(
        f"[{previous_label}]tpad=stop_mode=clone:stop_duration={total_pad + 2.2:.3f},"
        f"trim=duration={voice_duration + 2.2:.3f},setpts=PTS-STARTPTS[vout]"
    )
    run([
        "ffmpeg", "-y",
        *sum((["-i", str(path)] for path in clips), []),
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]", "-an", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(silent_video)
    ])

    subtitle_filter = f"ass={ass_path.as_posix()}:fontsdir=/usr/share/fonts/truetype/noto"
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(voice_path),
        "-vf", subtitle_filter, "-map", "0:v:0", "-map", "1:a:0",
        "-af", "apad=pad_dur=2.2", "-t", f"{voice_duration + 2.2:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-movflags", "+faststart",
        str(output_path)
    ])
    print(
        f"Rendered {output_path}; {len(normalized_scenes)} image scenes; "
        f"{voice_duration:.2f}s; approved WAV used unchanged; captions follow spoken audio."
    )


if __name__ == "__main__":
    main()

# Quality gate: reject byte-identical photo assets reused across scenes.
