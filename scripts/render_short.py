#!/usr/bin/env python3
"""Render a vertical Short with moving stills and captions aligned to the approved voice."""
import json
import hashlib
import math
import struct
import wave
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")
FPS = 30
CAPTION_DELAY = 1.0  # Correct the observed one-second early caption onset.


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
    # Cache word-level ASR timings by exact approved WAV bytes, narration,
    # and model configuration. Visual-only revisions reuse verified timings.
    cache_dir = ROOT / ".cache" / "whisper"
    cache_dir.mkdir(parents=True, exist_ok=True)
    audio_sha = hashlib.sha256(audio_path.read_bytes()).hexdigest()
    cache_key = hashlib.sha256(
        audio_path.read_bytes() + expected.encode("utf-8") +
        b"faster-whisper-medium-cpu-int8-v1"
    ).hexdigest()
    cache_path = cache_dir / f"{cache_key}.json"
    if cache_path.is_file():
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if cached.get("audio_sha256") == audio_sha and cached.get("words"):
            print(f"Reused {len(cached['words'])} cached Whisper word timings.")
            return [(float(a), float(b), str(token)) for a, b, token in cached["words"]]
    model = WhisperModel("medium", device="cpu", compute_type="int8")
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
        if similarity < 0.94:
            raise SystemExit("Caption transcript differs more than 6% from the approved narration; refusing to render inaccurate Arabic captions.")

        # Use the approved script's exact Arabic wording, while retaining the
        # word-level timestamps detected from the approved WAV. Whisper can
        # occasionally substitute a near-sounding word (e.g. ثانية/سنة).
        # Tokenize the approved text through the same Unicode normalization
        # used by the agreement check. NFKD separates Arabic diacritics and
        # presentation forms; strip combining marks before extracting words.
        normalized_expected = unicodedata.normalize("NFKD", expected)
        normalized_expected = "".join(
            ch for ch in normalized_expected if not unicodedata.combining(ch)
        )
        # The normalized tokens now match the agreement tokenizer exactly.
        expected_words = re.findall(r"[\u0621-\u064A0-9]+", normalized_expected)
        if len(expected_words) != len(expected_tokens) or not recognized_tokens:
            raise SystemExit(
                "Could not safely align approved Arabic words to audio timestamps "
                f"(display={len(expected_words)}, normalized={len(expected_tokens)}, "
                f"recognized={len(recognized_tokens)})."
            )
        # Align approved wording to Whisper's actual token sequence.
        # Exact matches keep their own timestamps; only small mismatch blocks
        # are interpolated locally, avoiding drift across the full narration.
        aligned = [None] * len(expected_words)
        matcher = SequenceMatcher(None, expected_tokens, recognized_tokens, autojunk=False)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for offset in range(i2 - i1):
                    a, b, _ = words[j1 + offset]
                    aligned[i1 + offset] = (a, b, expected_words[i1 + offset])
                continue
            source_block = words[j1:j2]
            if not source_block:
                left = next((aligned[k][1] for k in range(i1 - 1, -1, -1) if aligned[k]), 0.0)
                right = next((aligned[k][0] for k in range(i2, len(aligned)) if aligned[k]), voice_duration)
                span = max(0.12, right - left)
            else:
                left, right = source_block[0][0], source_block[-1][1]
                span = max(0.12, right - left)
            for offset in range(i2 - i1):
                a = left + span * offset / max(1, i2 - i1)
                b = left + span * (offset + 1) / max(1, i2 - i1)
                aligned[i1 + offset] = (a, max(a + 0.08, b), expected_words[i1 + offset])
        words = [item for item in aligned if item is not None]
        print("Caption wording locked to approved narration; ASR timings retained.")
    cache_path.write_text(json.dumps({
        "audio_sha256": audio_sha,
        "words": words
    }, ensure_ascii=False), encoding="utf-8")
    print(f"Cached {len(words)} word timings for this exact approved WAV.")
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
Style: Dahbak,Noto Sans Arabic,156,&H00FFFFFF,&H0000D7FF,&H00101420,&HAA000000,-1,0,1,6,3,2,64,64,270,1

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
        phrase_text = r"{\fad(110,100)\be1\fscx84\fscy84\t(0,190,\fscx100\fscy100)\blur1\t(0,190,\blur0)}" + "\u200f" + safe_phrase
        # Delay spoken captions to the audible onset, preserving ASR timing gaps.
        a = min(max(0.0, group_start + CAPTION_DELAY), voice_duration)
        b = min(max(a + 0.12, group_end + CAPTION_DELAY), voice_duration)
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{phrase_text}")

        # Context labels are rendered once in the scene title area below.
        # Avoid a duplicate per-caption tag that collided with the title.
 
    # Scene-matched motion graphics: compact labels, gold accent bars and a
    # soft moving light sweep. The photo/camera remains locked off.
    for scene in (scene_graphics or []):
        a = min(max(0.0, float(scene[0]) + CAPTION_DELAY), voice_duration)
        b = min(max(a + 0.5, float(scene[1]) + CAPTION_DELAY), voice_duration)
        title = str(scene[3] or "").strip()
        subtitle = str(scene[4] or "").strip()
        if not title:
            continue
        title_text = (r"{\an5\move(540,370,540,330,0,420)\fad(180,120)\bord7\shad4\blur0.35\fs104\fscx82\fscy82\t(0,420,\fscx100\fscy100)\1c&H0000D7FF&\3c&H00101420&}" + "\u200f" + title)
        lines.append(f"Dialogue: 3,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{title_text}")
        if subtitle:
            # Mobile-first supporting line: larger type, heavier outline and no tiny decorative rule.
            sub_text = (r"{\an5\move(540,455,540,435,0,360)\fad(180,120)\bord7\shad4\blur0.2\fs78\b1\1c&H00FFFFFF&\3c&H00101420&}" + "\u200f" + subtitle)
            lines.append(f"Dialogue: 3,{ass_time(a)},{ass_time(b)},Dahbak,,0,0,0,,{sub_text}")

    # Give the branded end card enough screen time and separate positioned
    # lines so Arabic text never collapses into one tiny horizontal sentence.
    # Keep the call-to-action on a clean, silent tail after the narration ends.
    end_start = voice_duration
    end_end = voice_duration + 3.2
    end_lines = [
        (760, 100, r"\1c&H0000D7FF&", "دهبك"),
        (890, 58, r"\1c&H00FFFFFF&", "اشترك وفعل جرس التنبيهات"),
        (990, 38, r"\1c&H0000D7FF&", "محتوى الذهب ببساطة ووضوح"),
    ]
    for y, size, color, label in end_lines:
        card_text = (r"{\an5\pos(540," + str(y) + r")\fad(160,100)\bord7\shad4\fs" + str(size) + color + "}" + "\u200f" + label)
        lines.append(f"Dialogue: 2,{ass_time(end_start)},{ass_time(end_end)},Dahbak,,0,0,0,,{card_text}")
    # Animated subscribe button: distinct CTA with a soft gold pulse.
    button_shape = (r"{\an7\pos(370,1090)\fad(220,180)\bord4\shad5\blur1\1c&H0000BFFF&\3c&H00FFFFFF&\p1}"
                    r"m 24 0 l 316 0 b 340 0 340 72 316 72 l 24 72 b 0 72 0 0 24 0{\p0}")
    lines.append(f"Dialogue: 2,{ass_time(end_start)},{ass_time(end_end)},Dahbak,,0,0,0,,{button_shape}")
    button_label = (r"{\an5\pos(540,1126)\fad(240,180)\bord5\shad4\fs54\b1\1c&H00101420&\3c&H00FFFFFF&\fscx86\fscy86\t(0,420,\fscx100\fscy100)}"
                    + "\u200f" + "اشترك الآن")
    lines.append(f"Dialogue: 2,{ass_time(end_start)},{ass_time(end_end)},Dahbak,,0,0,0,,{button_label}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")



def generate_sfx_track(path, duration, scene_starts):
    """Create restrained, original transition swishes and warm title chimes."""
    rate = 48000
    total = max(1, int(round(duration * rate)))
    samples = [0.0] * total

    def add_tone(start, length, f0, f1, gain):
        first = max(0, int(start * rate))
        count = min(int(length * rate), total - first)
        if count <= 0:
            return
        phase = 0.0
        for k in range(count):
            progress = k / max(1, count - 1)
            env = min(1.0, progress / 0.16, (1.0 - progress) / 0.34)
            env = max(0.0, env) ** 1.7
            freq = f0 + (f1 - f0) * progress
            phase += 2.0 * math.pi * freq / rate
            samples[first + k] += gain * env * (
                math.sin(phase) + 0.22 * math.sin(phase * 2.01)
            )

    add_tone(0.18, 0.42, 980, 620, 0.035)
    for start in scene_starts[1:]:
        add_tone(max(0.0, start - 0.16), 0.34, 520, 190, 0.045)
        add_tone(start + 0.06, 0.38, 1320, 880, 0.028)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        frames = bytearray()
        for value in samples:
            clipped = max(-0.95, min(0.95, value))
            frames.extend(struct.pack("<h", int(clipped * 32767)))
        wav.writeframes(frames)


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
        normalized_scenes.append((start, end, image_path, graphic_title, graphic_subtitle, str(scene.get("fit", "cover")), float(scene.get("brightness", 0.0)), float(scene.get("zoom", 1.0)), bool(scene.get("frame", False))))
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

    # Arabic kinetic captions pop in on the spoken beat; companion vector badges add topic cues.
    # JavaScript-driven kinetic overlays: progress rail, karat markers and glints.
    # These are graphics-only; source photography and camera framing remain locked.
    motion_ass = work_dir / f"{short_id}_motion.ass"
    run([
        "node", str(ROOT / "scripts" / "motion_graphics.js"),
        str(config_path), f"{voice_duration:.3f}", str(motion_ass)
    ])
    caption_motion_ass = work_dir / f"{short_id}_caption_motion.ass"
    run([
        "node", str(ROOT / "scripts" / "caption_motion.js"),
        str(config_path), f"{voice_duration:.3f}", f"{CAPTION_DELAY:.3f}", str(caption_motion_ass)
    ])
    with ass_path.open("a", encoding="utf-8") as ass_file:
        ass_file.write("\n" + motion_ass.read_text(encoding="utf-8"))
        ass_file.write("\n" + caption_motion_ass.read_text(encoding="utf-8"))

    clips = []
    for index, (start, end, image_path, _, _, fit_mode, brightness, zoom, add_frame) in enumerate(normalized_scenes, start=1):
        clip_path = work_dir / f"scene_{index:02}.mp4"
        seconds = end - start
        frames = max(1, int(round(seconds * FPS)))
        # Cinematic Ken Burns motion: a restrained progressive push-in with a
        # slight alternating drift, plus controlled contrast, color and detail.
        # Each source remains a distinct documentary photograph.
        if fit_mode == "contain":
            # Preserve the complete product/scale photo; use a softly blurred,
            # darkened duplicate as the vertical fill rather than harsh bars.
            vf = (
                "split[bg][fg];"
                "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,boxblur=28:10,eq=brightness=-0.24:saturation=1.12[back];"
                "[fg]scale=1080:1920:force_original_aspect_ratio=decrease[front];"
                "[back][front]overlay=(W-w)/2:(H-h)/2,"
                + ("drawbox=x=18:y=520:w=iw-36:h=880:color=0xD7A928@0.92:t=4," if add_frame else "")
                + "zoompan=z='min(max(zoom,pzoom)+0.00035,1.08)':"
                  "x='iw/2-(iw/zoom/2)+sin(on/48)*12':"
                  "y='ih/2-(ih/zoom/2)+cos(on/60)*10':"
                  "d=1:s=1080x1920:fps=30,"
                  "eq=contrast=1.06:saturation=1.10:gamma=1.01,"
                  "vignette=PI/5,unsharp=5:5:0.35:3:3:0.0,"
                  "setsar=1,format=yuv420p"
            )
            video_filter_option = ["-filter_complex", vf]
        else:
            vf = (
                "scale=1280:2276:force_original_aspect_ratio=increase,"
                + (f"scale=iw*{zoom}:ih*{zoom}," if zoom > 1.001 else "")
                + "crop=1280:2276,"
                + (f"eq=brightness={brightness}:contrast=1.04:saturation=1.10," if abs(brightness) > 0.001 else "")
                + "scale=1080:1920:flags=lanczos,"
                + "zoompan=z='min(max(zoom,pzoom)+0.0005,1.12)':"
                  "x='iw/2-(iw/zoom/2)+sin(on/42)*24':"
                  "y='ih/2-(ih/zoom/2)+cos(on/55)*18':"
                  "d=1:s=1080x1920:fps=30,"
                  "eq=contrast=1.08:saturation=1.14:gamma=1.015,"
                  "vignette=PI/5,unsharp=5:5:0.45:3:3:0.0,"
                  "setsar=1,format=yuv420p"
            )
            video_filter_option = ["-vf", vf]
        run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS),
            "-t", f"{seconds:.3f}", "-i", str(image_path),
            *video_filter_option, "-an", "-r", str(FPS),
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
        f"[{previous_label}]tpad=stop_mode=clone:stop_duration={total_pad + 3.2:.3f},"
        f"trim=duration={voice_duration + 3.2:.3f},setpts=PTS-STARTPTS[vout]"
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
    sfx_path = work_dir / f"{short_id}_original_sfx.wav"
    generate_sfx_track(sfx_path, voice_duration + 3.2, [scene[0] for scene in normalized_scenes])
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(voice_path), "-i", str(sfx_path),
        "-vf", subtitle_filter, "-filter_complex",
        "[1:a]aresample=48000[voice];[2:a]volume=0.24[sfx];[voice][sfx]amix=inputs=2:duration=longest:dropout_transition=0[aout]",
        "-map", "0:v:0", "-map", "[aout]", "-t", f"{voice_duration + 3.2:.3f}", "-r", str(FPS),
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
