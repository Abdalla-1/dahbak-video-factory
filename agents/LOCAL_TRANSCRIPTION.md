# Local speech transcription for Dahbak QA

This optional helper creates a timestamped Arabic transcript from an MP4 or audio file.
It runs Whisper locally through `faster-whisper`; it does not call a paid API,
upload media, modify the source, or publish anything.

## Requirements

- Python 3.10+
- FFmpeg installed and available on `PATH`
- `python -m pip install faster-whisper`

## Run

```bash
python scripts/transcribe_video_audio.py input.mp4 --out qa-transcript --model small --language ar
```

Outputs:
- `transcript.json`: segments with start/end timestamps, detected language and limitations.
- `transcript.srt`: subtitle file for timeline comparison.
- `transcript.txt`: plain transcript.

Use `--language auto` to ask Whisper to detect the language. Models `tiny`,
`base`, `small`, and `medium` are supported.
The `small` model is the default balance for multilingual Arabic; `medium`
may improve accuracy but needs more RAM, storage, and processing time. On a low-memory computer,
try `tiny` or `base`.

## QA rules

- Treat output as a draft, not a verified transcript. Egyptian dialect, proper nouns, figures,
  carat values, and financial terms need human listening checks.
- Compare the SRT timestamps with scene changes and on-screen captions; the transcript cannot
  judge visual relevance by itself.
- Preserve the approved narration WAV and approved MP4. This helper only reads the input.
- Do not mark audio/caption QA complete until a human has listened to the complete rendered video.
- This is an optional local tool. It is not wired into CI and has not been run on the pilot.
