# Dahbak Video Factory

A manual render pipeline for Arabic YouTube Shorts.

## Current production contract

The renderer does **not** generate speech. Each approved Short must provide:
- `content/shorts/<short_id>/script.json` with timed captions.
- `content/shorts/<short_id>/voice.wav` containing the approved Gemini TTS voice track.
- `content/shorts/<short_id>/background.mp4` containing the approved visual edit.

The workflow is manually triggered from GitHub Actions and produces an MP4 artifact. It does not publish, schedule, or automatically generate content for YouTube.

See [content/shorts/README.md](content/shorts/README.md) for the asset format and timing requirements.
